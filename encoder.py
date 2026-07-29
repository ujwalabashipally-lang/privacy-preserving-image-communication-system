import cv2
import random
from key_generator import seed_random


def text_to_binary(text):
    return ''.join(format(ord(i), '08b') for i in text)


def encode_image(image_path, message, password, output_path):

    img = cv2.imread(image_path)

    message += "#####"

    binary = text_to_binary(message)

    seed_random(password)

    rows, cols, _ = img.shape

    pixels = [(i, j) for i in range(rows) for j in range(cols)]

    random.shuffle(pixels)

    index = 0

    for (i, j) in pixels:

        for k in range(3):

            if index < len(binary):

                pixel = int(img[i][j][k])

                pixel = (pixel & 254) | int(binary[index])

                img[i][j][k] = pixel

                index += 1

    cv2.imwrite(output_path, img)