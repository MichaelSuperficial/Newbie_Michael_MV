#!/bin/bash

read -p "Введите массу тела:" MASS

read -p "Введите свой рост:" HEIGHT

RESULT=$(( MASS * 10000 / (HEIGHT * HEIGHT) ))
echo $RESULT
