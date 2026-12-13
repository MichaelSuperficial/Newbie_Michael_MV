# -*- coding: utf-8 -*-
"""Задание 4-10-2. Сумма чётных чисел от 1 до 15 (цикл while)."""

i = 1
sum_even = 0

while i < 16:
    if i % 2 == 0:
        sum_even = sum_even + i
    i = i + 1

print("Сумма чётных чисел от 1 до 15:", sum_even)
