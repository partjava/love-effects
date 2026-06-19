package com.java622p.wenzhi;

import java.awt.Color;
import java.awt.Graphics;
import java.util.Random;


class BeaClassDemo {
    public boolean sleep = true;
    private int energy, patch, length, width, height, G, Xx, Xy, Ex[], Ey[], x,
            y, Red, Blue, Green, t;
    private Random random;


    public BeaClassDemo(int a, int b, int g) {
        width = a;
        height = b;
        G = g;
    }


    public void init(int e, int p, int l, long seed) {
        int i;


        energy = e;
        patch = p;
        length = l;
        // 创建一个带种子的随机数生成器
        random = new Random(seed);
        Ex = new int[patch];
        Ey = new int[patch];
        // 初始化颜色，使用六种颜色
        switch ((int) (Math.random() * 6)) {
            case 0:
                Red = 255;
                Blue = 0;
                Green = 0;
                break;
            case 1:
                Red = 0;
                Blue = 255;
                Green = 0;
                break;
            case 2:
                Red = 0;
                Blue = 0;
                Green = 255;
                break;
            case 3:
                Red = 255;
                Blue = 255;
                Green = 0;
                break;
            case 4:
                Red = 255;
                Blue = 0;
                Green = 255;
                break;
            case 5:
                Red = 0;
                Blue = 255;
                Green = 255;
                break;
        }
        Xx = (int) (Math.random() * width / 2) + width / 4;
        Xy = (int) (Math.random() * height / 2) + height / 4;
        for (i = 0; i < patch; i++) {
            Ex[i] = (int) (Math.random() * energy) - energy / 2;
            Ey[i] = (int) (Math.random() * energy * 7 / 8) - energy / 8;
        }
    }


    public void start() {
        t = 0;
        sleep = false;
    }


    public void show(Graphics g) {
        if (!sleep)
            if (t < length) {
                int i;
                double s;
                Color color;
                // 增大粒子大小，这里将线条宽度增加，使用 drawLine 模拟变大的粒子
                if (g instanceof java.awt.Graphics2D) {
                    ((java.awt.Graphics2D) g).setStroke(new java.awt.BasicStroke(3));
                }
                for (i = 0; i < patch; i++) {
                    s = (double) t / 100;
                    x = (int) (Ex[i] * s);
                    y = (int) (Ey[i] * s - G * s * s);
                    g.setColor(new Color(Red, Blue, Green));
                    g.drawLine(Xx + x, Xy - y, Xx + x, Xy - y);
                    if (t >= length / 2) {
                        int j;
                        for (j = 0; j < 2; j++) {
                            s = (double) ((t - length / 2) * 2 + j) / 100;
                            x = (int) (Ex[i] * s);
                            y = (int) (Ey[i] * s - G * s * s);
                            g.setColor(Color.black);
                            g.drawLine(Xx + x, Xy - y, Xx + x, Xy - y);
                        }
                    }
                }
                t++;
            } else {
                sleep = true;
            }
    }
}