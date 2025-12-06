#!/usr/bin/env python
#coding=utf-8

"""
[DEMO VERSION] CAPTCHA Solving Pipeline

** Refactoring Note **: 
For this demo, I have refactored and consolidated logic from three separate production modules 
(`imgProcess.py`, `crop.py`, `picTostr.py`) into this single, unified utility module.
This improves readability and cohesiveness for the demonstration.

This module demonstrates:
1. Image Preprocessing: Cropping, Grayscale Conversion, Binary Thresholding.
2. Noise Reduction: Custom algorithm to remove salt-and-pepper noise.
3. OCR Integration: Using Tesseract to extract text from processed images.
"""

from PIL import Image
import pytesseract

# --- Image Preprocessing Functions ---

def crop_image(image_path, box, save_path):
    """Crops the screenshot to extract only the captcha area."""
    with Image.open(image_path) as img:
        cropped_img = img.crop(box)
        cropped_img.save(save_path)
    return Image.open(save_path)

def binarize_image(image, threshold=80):
    """Converts image to grayscale and applies binary thresholding."""
    image = image.convert("L")  # Convert to grayscale
    pixels = image.load()
    
    for x in range(image.width):
        for y in range(image.height):
            if pixels[x, y] > threshold:
                pixels[x, y] = 255  # White
            else:
                pixels[x, y] = 0    # Black
    return image

def denoise_image(image):
    """
    Removes isolated noise pixels (salt-and-pepper noise) 
    by checking neighbor pixel connectivity.
    """
    pixels = image.load()
    w, h = image.size
    
    for x in range(1, w-1):
        for y in range(1, h-1):
            # Count number of white neighbors
            white_neighbors = 0
            if pixels[x, y-1] > 245: white_neighbors += 1
            if pixels[x, y+1] > 245: white_neighbors += 1
            if pixels[x-1, y] > 245: white_neighbors += 1
            if pixels[x+1, y] > 245: white_neighbors += 1
            
            # If a pixel is surrounded by white space, it's likely noise
            if white_neighbors > 3:
                pixels[x, y] = 255
                
    return image

# --- Main Solver Interface ---

def solve_captcha(image_path_or_obj):
    """
    Main pipeline: Preprocess -> OCR -> Text
    """
    if isinstance(image_path_or_obj, str):
        img = Image.open(image_path_or_obj)
    else:
        img = image_path_or_obj

    # 1. Preprocessing Pipeline
    img = binarize_image(img)
    img = denoise_image(img)
    
    # 2. OCR Execution (using Tesseract)
    # Config: whitelist uppercase letters only to improve accuracy
    ocr_config = "-c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ --psm 7"
    text = pytesseract.image_to_string(img, config=ocr_config)
    
    # 3. Clean Result
    return text.strip().upper().replace(" ", "")

if __name__ == "__main__":
    # Demo usage
    print("Testing CAPTCHA solver...")
    # result = solve_captcha("demo_captcha.png")
    # print(f"Solved Text: {result}")
