#include <iostream>
#include <ctime>
#include <windows.h>
#include <string>
#include <locale>
#include <vector>
#include <random>
#include <thread>
#include <chrono>

// 函数：在指定位置输出一个烟花粒子
void displayFireworkParticle(HANDLE hConsole, int x, int y, int color) {
    COORD coord;
    coord.X = x;
    coord.Y = y;
    SetConsoleCursorPosition(hConsole, coord);
    SetConsoleTextAttribute(hConsole, color);
    std::wcout << L"*";
    std::wcout.flush();
}

// 函数：生成烟花特效形成 "元旦快乐" 的文字
void displayNewYearFireworks() {
    HANDLE hConsole = GetStdHandle(STD_OUTPUT_HANDLE);
    std::default_random_engine gen(std::random_device{}());
    std::uniform_int_distribution<> colorDist(1, 15);  // 不同的颜色
    std::uniform_int_distribution<> xDist(0, 160);  // 控制台宽度范围
    std::uniform_int_distribution<> yDist(0, 50);  // 控制台高度范围
    std::vector<std::pair<int, int>> particles;  // 存储粒子位置

    // 定义 "元旦快乐" 的字符矩阵表示，横排显示
    std::vector<std::string> newYearText = {
        "  ****    * ** *     *      *          * * * * *    *",
        " ******   *    *  *  *  * * * * *     *    *        *",
        "  * *     ******  *  * *    *   *     * * * * * *   *",
        " *  *     *    *  *  *  * * * * * * *      *        *",
        "*   *     * ** *     *   *     *        *  *  *     ",
        "*    *  **********   *  *        *    *    *    *   *"
    };

    // 遍历字符矩阵，将有 '*' 的位置添加到粒子位置中，并将这些粒子设置为白色
    for (size_t y = 0; y < newYearText.size(); ++y) {
        for (size_t x = 0; x < newYearText[y].length(); ++x) {
            if (newYearText[y][x] == '*') {
                particles.emplace_back(x * 2 + 10, y + 5); // 调整粒子位置，避免占用前两行，调整间距为 2
                displayFireworkParticle(hConsole, x * 2 + 10, y + 5, FOREGROUND_RED | FOREGROUND_GREEN | FOREGROUND_BLUE | FOREGROUND_INTENSITY);
            }
        }
    }

    // 模拟烟花绽放
    for (int i = 0; i < 5; ++i) {  // 绽放的阶段
        // 增加全屏烟花粒子
        for (int j = 0; j < 20; ++j) {
            int x = xDist(gen);
            int y = yDist(gen);
            particles.emplace_back(x, y);
            displayFireworkParticle(hConsole, x, y, colorDist(gen));
        }
        std::this_thread::sleep_for(std::chrono::milliseconds(100)); // 延长显示时间
    }

    // 暂停一段时间，让烟花停留
    std::this_thread::sleep_for(std::chrono::seconds(5));

    // 清除烟花
    for (auto& p : particles) {
        COORD coord;
        coord.X = p.first;
        coord.Y = p.second;
        SetConsoleCursorPosition(hConsole, coord);
        std::wcout << L" ";
        std::wcout.flush();
    }
    SetConsoleTextAttribute(hConsole, FOREGROUND_RED | FOREGROUND_GREEN | FOREGROUND_BLUE);
}

int main() {
    // 设置本地化，确保支持中文
    std::locale::global(std::locale(".utf8"));
    // 获取当前时间
    time_t currentTime = time(nullptr);
    // 定义 tm 结构体并设置为当前时间
    struct tm timeInfo;
    if (localtime_s(&timeInfo, &currentTime) != 0) {
        std::cerr << "Error converting time" << std::endl;
        return 1;
    }
    // 元旦节的时间（以秒为单位）
    timeInfo.tm_year += 1;
    timeInfo.tm_mon = 0;
    timeInfo.tm_mday = 1;
    timeInfo.tm_hour = 0;
    timeInfo.tm_min = 0;
    timeInfo.tm_sec = 0;
    time_t newYear = mktime(&timeInfo);
    if (newYear == -1) {
        std::cerr << "Error calculating New Year's time" << std::endl;
        return 1;
    }
    // 计算倒计时（以秒为单位）
    int countdown = difftime(newYear, currentTime);
    // 计算倒计时（以天、小时、分钟和秒为单位）
    int days = countdown / 86400;
    countdown -= days * 86400;
    int hours = countdown / 3600;
    countdown -= hours * 3600;
    int minutes = countdown / 60;
    countdown -= minutes * 60;
    int seconds = countdown;
    // 输出倒计时
    std::wcout << L"2025元旦节倒计时：" << days << L"天 " << hours << L"小时 " << minutes << L"分钟 " << seconds << L"秒" << std::endl;
    std::wcout.flush();  // 刷新输出缓冲区

    // 设置控制台输出编码为 UTF-8
    if (SetConsoleOutputCP(65001) == 0) {
        std::cerr << "Failed to set console output code page" << std::endl;
        return 1;
    }

    // 输出特效文字 "元旦快乐" 一行显示
    std::wstring happyNewYear = L"2025元旦快乐";
    HANDLE hConsole = GetStdHandle(STD_OUTPUT_HANDLE);
    // 输出 "元旦快乐" 并设置颜色特效
    int colorAttributes[] = {
        FOREGROUND_RED | FOREGROUND_GREEN | FOREGROUND_BLUE | FOREGROUND_INTENSITY  // 白色
    };
    for (size_t i = 0; i < happyNewYear.length(); ++i) {
        SetConsoleTextAttribute(hConsole, colorAttributes[0]);  // 为每个字符设置白色
        std::wcout << happyNewYear[i];
        std::wcout.flush();  // 刷新输出缓冲区
        Sleep(100);
    }
    std::wcout << std::endl;
    // 恢复默认颜色
    SetConsoleTextAttribute(hConsole, FOREGROUND_RED | FOREGROUND_GREEN | FOREGROUND_BLUE);
    std::wcout.flush();  // 刷新输出缓冲区

    // 输出烟花特效形成 "元旦快乐" 的文字
    displayNewYearFireworks();

    return 0;
}