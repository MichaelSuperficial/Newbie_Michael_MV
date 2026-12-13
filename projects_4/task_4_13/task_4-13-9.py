# -*- coding: utf-8 -*-
"""Задание 4-13-9. Сумма всех нечётных элементов массива."""

numbers = list(map(int, input("Введите элементы массива через пробел: ").split()))
total = 0
i = 0

while i < len(numbers):
    if numbers[i] % 2 != 0:
        total = total + numbers[i]
    i = i + 1

print("Сумма нечётных элементов массива:", total)
