# -*- coding: utf-8 -*-
"""Задание 4-13-8. Количество положительных чисел в массиве."""

numbers = list(map(float, input("Введите элементы массива через пробел: ").split()))
count = 0
i = 0

while i < len(numbers):
    if numbers[i] > 0:
        count = count + 1
    i = i + 1

print("Количество положительных чисел:", count)
