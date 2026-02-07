
import gradio as gr
import os
from core import TextRemoverEngine
import numpy as np
from PIL import Image
import cv2

# Initialize Engine (Global)
try:
    engine = TextRemoverEngine()
except Exception as e:
    print(f"Critical Error: Failed to load AI engine. {e}")
    engine = None

def run_batch_process(files, auto_text, dilation, snipe_mask_dict):
    """
    Handler for Batch Processing with optional Global Snipe Mask.
    Returns: (zip_path, image_list) for download and preview
    """
    if not files:
        return None, []
    
    # 1. Extract Global Snipe Mask (if defined)
    global_mask = None
    if snipe_mask_dict is not None:
        # Check layers first
        if snipe_mask_dict.get('layers'):
            for layer in snipe_mask_dict['layers']:
                if layer is not None:
                    mask_np = np.array(layer)
                    if len(mask_np.shape) == 3 and mask_np.shape[2] == 4:
                        alpha = mask_np[:, :, 3]
                        if np.max(alpha) > 0:
                            if global_mask is None:
                                global_mask = alpha
                            else:
                                global_mask = cv2.bitwise_or(global_mask, alpha)
        
        # Check composite diff as fallback
        if global_mask is None and snipe_mask_dict.get('composite') is not None and snipe_mask_dict.get('background') is not None:
             comp = snipe_mask_dict['composite']
             bg = snipe_mask_dict['background']
             # Ensure RGB
             if len(comp.shape) == 3 and comp.shape[2] == 4: comp = cv2.cvtColor(comp, cv2.COLOR_RGBA2RGB)
             if len(bg.shape) == 3 and bg.shape[2] == 4: bg = cv2.cvtColor(bg, cv2.COLOR_RGBA2RGB)
                 
             if comp.shape == bg.shape:
                 diff = cv2.absdiff(comp, bg)
                 gray_diff = cv2.cvtColor(diff, cv2.COLOR_RGB2GRAY)
                 _, diff_mask = cv2.threshold(gray_diff, 10, 255, cv2.THRESH_BINARY)
                 if np.max(diff_mask) > 0:
                     global_mask = diff_mask

    results = []
    output_dir = "batch_output"
    
    # Clear output directory before processing to avoid duplicates
    if os.path.exists(output_dir):
        import shutil
        shutil.rmtree(output_dir)
    os.makedirs(output_dir)
    
    print(f"開始處理 {len(files)} 張圖片...")

    for i, file_obj in enumerate(files):
        try:
            print(f"[{i+1}/{len(files)}] 處理中: {os.path.basename(file_obj.name)}")
            
            # Load target image
            img = Image.open(file_obj.name).convert('RGB')
            img_np = np.array(img)
            
            # Prepare this image's specific mask
            current_mask = None
            if global_mask is not None:
                # Resize global mask to match current image size
                if global_mask.shape[:2] != img_np.shape[:2]:
                    # Use nearest neighbor to keep mask sharp
                    current_mask = cv2.resize(global_mask, (img_np.shape[1], img_np.shape[0]), interpolation=cv2.INTER_NEAREST)
                else:
                    current_mask = global_mask.copy()

            # Process
            res = engine.process_image(img_np, mask_input=current_mask, auto_text_remove=auto_text, dilation=dilation)
            
            # Save with index to avoid duplicates
            original_filename = os.path.basename(file_obj.name)
            name, ext = os.path.splitext(original_filename)
            save_path = os.path.join(output_dir, f"{i+1:03d}_clean_{name}{ext}")
            res.save(save_path)
            results.append(save_path)
            print(f"✓ 完成: {save_path}")
            
        except Exception as e:
            print(f"✗ 錯誤 {file_obj.name}: {e}")
    
    print(f"全部完成！共處理 {len(results)} 張圖片。")
    
    # Create ZIP file for batch download
    if results:
        import zipfile
        from datetime import datetime
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        zip_filename = f"cleaned_images_{timestamp}.zip"
        zip_path = os.path.join(output_dir, zip_filename)
        
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for file_path in results:
                zipf.write(file_path, os.path.basename(file_path))
        
        print(f"📦 已打包: {zip_path}")
        return zip_path, results
    
    return None, []

# --- CSS Styling for "Pro Look" with RWD ---
custom_css = """
body { 
    background-color: #0b0f19; 
    color: #e0e0e0; 
    margin: 0;
    padding: 0;
}
#main-container { 
    width: 100%; 
    max-width: 100%;
    margin: 0 auto; 
    padding: 1rem;
}
h1 { 
    text-align: center; 
    color: #4b6cb7; 
    font-weight: 800; 
    font-size: clamp(1.5rem, 5vw, 2.5rem); 
    margin-bottom: 0.5rem; 
    line-height: 1.2;
}
.gr-markdown h3 {
    font-size: clamp(1rem, 3vw, 1.5rem);
}
.gr-markdown small {
    font-size: clamp(0.75rem, 2vw, 0.875rem);
}
.gr-button-primary { 
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
    border: none; 
    box-shadow: 0 4px 15px rgba(0,0,0,0.2);
    transition: all 0.3s ease;
    font-size: clamp(0.875rem, 2.5vw, 1rem);
    padding: 0.75rem 1.5rem;
}
.gr-button-primary:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 20px rgba(0,0,0,0.3);
}
.gr-form { 
    border-radius: 15px; 
    overflow: hidden; 
    border: 1px solid #2d3748; 
}

/* Mobile optimization */
@media (max-width: 768px) {
    #main-container {
        padding: 0.5rem;
    }
    h1 {
        font-size: 1.5rem;
        margin-bottom: 0.5rem;
    }
    .gr-markdown h3 {
        font-size: 1.1rem;
    }
    .gr-button-primary {
        width: 100%;
        font-size: 1rem;
        padding: 1rem;
    }
    /* Stack columns vertically on mobile */
    .gradio-row {
        flex-direction: column !important;
    }
}
"""

# Use a dark, modern theme foundation
theme = gr.themes.Base(
    primary_hue="indigo",
    secondary_hue="slate",
    neutral_hue="slate",
    font=[gr.themes.GoogleFont("Inter"), "ui-sans-serif", "system-ui", "sans-serif"]
).set(
    body_background_fill="#0f172a",
    body_background_fill_dark="#0f172a",
    block_background_fill="#1e293b",
    block_background_fill_dark="#1e293b",
    block_border_width="0px",
    block_shadow="0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06)"
)

with gr.Blocks(title="✨ AI 魔法去字機", css=custom_css, theme=theme) as app:
    
    with gr.Row(elem_id="header"):
        gr.Markdown("# ✨ AI 魔法去字機")

    gr.Markdown("### 🚀 專業級圖像去字與修復工具 | 採用 PaddleOCR 與 LaMa 技術", elem_id="subtitle")
    
    with gr.Row():
        # Column 1: Snipe Setup
        with gr.Column():
            gr.Markdown("### 🎯 設定狙擊範圍（選填）")
            gr.Markdown("<small>上傳一張範例圖，標記固定要去除的位置（如浮水印）。<br>💡 <b>提示：</b>如果只想去除文字，此區可留空。</small>")
            snipe_editor = gr.ImageEditor(
                label="畫出要去除的固定位置",
                brush=gr.Brush(colors=["#FF0000"], color_mode="fixed", default_size=10), 
                eraser=gr.Eraser(default_size=10),
                type="numpy",
                height=400,
                interactive=True
            )

        # Column 2: Batch Upload & Action
        with gr.Column():
            gr.Markdown("### 📂 批次圖片上傳")
            file_input = gr.File(
                label="拖曳或選擇要處理的圖片", 
                file_count="multiple", 
                file_types=["image"], 
                height=200
            )
            
            with gr.Accordion("⚙️ 處理參數設定", open=True):
                batch_check_auto = gr.Checkbox(label="✅ 自動偵測並去除文字", value=True)
                batch_dilation = gr.Slider(minimum=1, maximum=10, step=1, value=4, label="💪 修補擴張力度（數值越大，去除越徹底）")
            
            btn_batch = gr.Button("🚀 開始批次處理", variant="primary", size="lg")

    gr.Markdown("### 📦 處理結果")
    
    # Download button (hidden by default, shown after processing)
    download_file = gr.File(label="📥 點擊下載所有圖片（ZIP 壓縮檔）", interactive=False, visible=True)
    
    # Gallery for preview
    gallery_output = gr.Gallery(
        label="處理完成的圖片（點擊可單獨下載）", 
        columns=[5, 3, 2],  # Desktop: 5 cols, Tablet: 3 cols, Mobile: 2 cols
        height=500, 
        object_fit="contain",
        show_label=True
    )
    
    btn_batch.click(run_batch_process, inputs=[file_input, batch_check_auto, batch_dilation, snipe_editor], outputs=[download_file, gallery_output])

if __name__ == "__main__":
    app.launch(server_name="0.0.0.0", server_port=7860)
