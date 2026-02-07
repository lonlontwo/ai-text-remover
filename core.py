
import cv2
import numpy as np
import shutil
import warnings
from paddleocr import PaddleOCR
from simple_lama_inpainting import SimpleLama
from PIL import Image
import os

# Suppress warnings
warnings.filterwarnings("ignore")

class TextRemoverEngine:
    def __init__(self, use_gpu=False):
        print("Initializing TextRemoverEngine...")
        self.use_gpu = use_gpu
        
        # Initialize PaddleOCR
        try:
            print("Loading PaddleOCR model...")
            self.ocr = PaddleOCR(use_angle_cls=True, lang='ch')
        except Exception as e:
            print(f"Error initializing PaddleOCR: {e}")
            raise

        # Initialize LaMa
        try:
            print("Loading LaMa Inpainting model...")
            self.lama = SimpleLama()
        except Exception as e:
            print(f"Error initializing LaMa: {e}")
            raise
            
        print("Initialization complete.")

    def process_image(self, image_input, mask_input=None, auto_text_remove=True, dilation=4):
        """
        Core function to process a single image.
        Args:
            image_input: Numpy array (RGB) or PIL Image.
            mask_input: Optional numpy array (mask drawn by user).
            auto_text_remove: Boolean, whether to run OCR detection.
            dilation: Kernel iterations for mask expansion.
        Returns:
            Processed PIL Image.
        """
        # Convert input to proper numpy (BGR for cv2/paddle) and PIL format
        if isinstance(image_input, Image.Image):
            img_pil_base = image_input
            img_cv2 = cv2.cvtColor(np.array(image_input), cv2.COLOR_RGB2BGR)
        else:
            img_cv2 = cv2.cvtColor(image_input, cv2.COLOR_RGB2BGR)
            img_pil_base = Image.fromarray(image_input)

        final_mask = np.zeros(img_cv2.shape[:2], dtype=np.uint8)

        # 1. Handle Manual Mask (User Brush)
        if mask_input is not None:
             # Gradio brush mask comes as a dict with 'image' usually, but depending on tool
             # If it's pure numpy array (from sketch tool)
             if isinstance(mask_input, np.ndarray):
                 # Resize mask to image size if needed (Gradio sometimes scales)
                 if mask_input.shape[:2] != final_mask.shape[:2]:
                     mask_input = cv2.resize(mask_input, (final_mask.shape[1], final_mask.shape[0]))
                 
                 # If mask is 3-channel, convert to 1-channel
                 if len(mask_input.shape) == 3:
                     # Check if it's an alpha layer or just black/white
                     final_mask = cv2.cvtColor(mask_input, cv2.COLOR_RGB2GRAY)
                 else:
                     final_mask = mask_input

                 # Binarize mask (ensure 0 or 255)
                 _, final_mask = cv2.threshold(final_mask, 127, 255, cv2.THRESH_BINARY)
             
             # Gradio sometimes passes explicit mask in a dict structure for ImageEditor
             elif isinstance(mask_input, dict) and 'mask' in mask_input:
                 mask_img = mask_input['mask']
                 pass # Handling needs to be specific to component type (we will use simple Image input first)

        # 2. Handle Auto Text Detection (OCR)
        if auto_text_remove:
            result = self.ocr.ocr(img_cv2)
            ocr_mask = np.zeros(img_cv2.shape[:2], dtype=np.uint8)
            
            if result and result[0]:
                for line in result[0]:
                    box = np.array(line[0], dtype=np.int32)
                    cv2.fillPoly(ocr_mask, [box], 255)
            
            # Combine OCR mask with Manual Mask
            final_mask = cv2.bitwise_or(final_mask, ocr_mask)

        # 3. Apply Dilation
        if np.count_nonzero(final_mask) > 0:
            kernel = np.ones((7, 7), np.uint8) # Default strength
            scaled_dilation = max(1, int(dilation))
            final_mask = cv2.dilate(final_mask, kernel, iterations=scaled_dilation)

            # 4. Inpainting
            mask_pil = Image.fromarray(final_mask).convert('L')
            
            try:
                result_pil = self.lama(img_pil_base, mask_pil)
                return result_pil
            except Exception as e:
                print(f"Inpainting failed: {e}")
                return img_pil_base # Return original on failure
        else:
            # No mask found (neither manual nor text detected)
            return img_pil_base

