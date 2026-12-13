# -*- coding: utf-8 -*-
"""Задание 4-13-7. Среднее арифметическое элементов массива."""

numbers = list(map(float, input("Введите элементы массива через пробел: ").split()))
n = len(numbers)

if n == 0:
    print("Массив пуст.")
else:
    total = 0
    i = 0
    while i < n:
        total = total + numbers[i]
        i = i + 1
    avg = total / n
    print("Среднее арифметическое элементов массива:", avg)
