# -*- coding: utf-8 -*-
"""Задание 4-13-10. Сумма элементов с нечётными индексами."""

numbers = list(map(float, input("Введите элементы массива через пробел: ").split()))
total = 0
i = 1

while i < len(numbers):
    total = total + numbers[i]
    i = i + 2

print("Сумма элементов с нечётными индексами:", total)
