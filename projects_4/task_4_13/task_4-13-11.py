# -*- coding: utf-8 -*-
"""Задание 4-13-11. Среднее элементов с чётными индексами."""

numbers = list(map(float, input("Введите элементы массива через пробел: ").split()))
total = 0
count = 0
i = 0

while i < len(numbers):
    total = total + numbers[i]
    count = count + 1
    i = i + 2

if count == 0:
    print("В массиве нет элементов с чётными индексами.")
else:
    avg = total / count
    print("Среднее арифметическое элементов с чётными индексами:", avg)
