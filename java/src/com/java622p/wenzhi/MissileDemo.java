package com.java622p.wenzhi;

import javax.swing.JFrame;
import java.awt.Color;
import java.awt.Font;
import java.awt.Graphics;
import java.awt.Graphics2D;
import java.awt.Image;
import java.awt.RenderingHints;
import java.util.Random;


public class MissileDemo extends JFrame implements Runnable {
    public int speed, variability, Max_Number, Max_Energy, Max_Patch,
            Max_Length, G;
    private int width, height;
    private Thread thread = null;
    private BeaClassDemo bcd[];
    private Image bufferImage;


    public MissileDemo() {
        initComponents();
    }


    private void initComponents() {
        setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE);
        setSize(1600, 1200);
        width = getWidth() - 1;
        height = getHeight() - 1;
        speed = 100;                        // 烟花绽放的速度
        variability = 20;
        Max_Number = 10000;                    // 可发出烟花的最大数目
        Max_Energy = width + 50;
        Max_Patch = 666;                    // 最大的斑点数
        Max_Length = 180;                    // 斑点的最大距离
        G = 500;                            // 向地面弯曲的力度
        bcd = new BeaClassDemo[Max_Number];
        for (int i = 0; i < Max_Number; i++)
            bcd[i] = new BeaClassDemo(width, height, G);
    }


    public void start() {
        if (thread == null) {
            thread = new Thread(this);
            thread.start();
        }
    }


    public void run() {
        int i;
        int E = (int) (Math.random() * Max_Energy * 3 / 4) + Max_Energy / 4 + 1;
        int P = (int) (Math.random() * Max_Patch * 3 / 4)    // 烟花的斑点数
                + Max_Patch / 4 + 1;
        int L = (int) (Math.random() * Max_Length * 3 / 4)    // 烟花可发射出的距离
                + Max_Length / 4 + 1;
        long S = (long) (Math.random() * 100000);
        boolean sleep;
        while (true) {
            try {
                Thread.sleep(500 / speed);
            } catch (InterruptedException x) {
            }
            sleep = true;
            for (i = 0; i < Max_Number; i++)
                sleep = sleep && bcd[i].sleep;
            if (sleep && Math.random() * 100 < variability) {
                E = (int) (Math.random() * Max_Energy * 3 / 4) + Max_Energy / 4
                        + 1;
                P = (int) (Math.random() * Max_Patch * 3 / 4) + Max_Patch / 4
                        + 1;
                L = (int) (Math.random() * Max_Length * 3 / 4) + Max_Length / 4
                        + 1;
                S = (long) (Math.random() * 10000);
            }
            for (i = 0; i < Max_Number; i++) {
                if (bcd[i].sleep && Math.random() * Max_Number * L < 2) {
                    bcd[i].init(E, P, L, S);
                    bcd[i].start();
                }
            }
            repaint();
        }
    }


    @Override
    public void paint(Graphics g) {
        if (bufferImage == null) {
            bufferImage = createImage(width, height);
        }
        Graphics2D g2d = (Graphics2D) bufferImage.getGraphics();
        // 开启抗锯齿，使绘制更平滑
        g2d.setRenderingHint(RenderingHints.KEY_ANTIALIASING, RenderingHints.VALUE_ANTIALIAS_ON);
        g2d.setColor(Color.black);
        g2d.fillRect(0, 0, width, height);
        for (int i = 0; i < bcd.length; i++) {
            bcd[i].show(g2d);
        }
        // 绘制文字
        g2d.setColor(Color.white);
        Font font = new Font("宋体", Font.BOLD, 50);
        g2d.setFont(font);
        int stringWidth = g2d.getFontMetrics(font).stringWidth("2025元旦快乐!!!");
        int stringHeight = g2d.getFontMetrics(font).getHeight();
        int x = (width - stringWidth) / 2;
        int y = (height - stringHeight) / 2;
        g2d.drawString("2025元旦快乐!!!", x, y);
        g.drawImage(bufferImage, 0, 0, this);
    }


    public static void main(String[] args) {
        MissileDemo demo = new MissileDemo();
        demo.setVisible(true);
        demo.start();
    }
}