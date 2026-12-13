# -*- coding: utf-8 -*-
"""Задание 4-10-1. Сумма чётных чисел от 1 до 15 (цикл for)."""

sum_even = 0

for i in range(1, 16):
    if i % 2 == 0:
        sum_even = sum_even + i

print("Сумма чётных чисел от 1 до 15:", sum_even)
