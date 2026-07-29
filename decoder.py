import cv2
import random
from key_generator import seed_random


def binary_to_text(binary):

    text=""

    for i in range(0,len(binary),8):

        byte=binary[i:i+8]

        text+=chr(int(byte,2))

    return text


def decode_image(image_path,password):

    img=cv2.imread(image_path)

    seed_random(password)

    rows,cols,_=img.shape

    pixels=[(i,j) for i in range(rows) for j in range(cols)]

    random.shuffle(pixels)

    binary=""

    for (i,j) in pixels:

        for k in range(3):

            binary+=str(img[i][j][k] & 1)

    message=binary_to_text(binary)

    return message.split("#####")[0]