# -*- coding: utf-8 -*-
"""Задание 4-12-1. Сортировка массива пузырьком."""

array = [7, 3, 8, 1, 4, 6, 2, 5]
n = len(array)

for i in range(n - 1):
    for j in range(n - 1 - i):
        if array[j] > array[j + 1]:
            array[j], array[j + 1] = array[j + 1], array[j]

print("Отсортированный массив:", array)
