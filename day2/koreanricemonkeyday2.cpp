#include <iostream>
#include<fstream>
#include<unordered_map>
#include<vector>
#include<algorithm>

using namespace std;

int main(int argc, char* argv[]) {
    ifstream file(argc > 1 ? argv[1] : "koreanricemonkeyinput.txt");

    if (!file) {
        cerr << "Unable to open koreanricemonkeyinput.txt\n";
        return 1;
    }

    long long total = 0;
    int cur = 0;
    char next;
    int num;

    int list[6] = {0, 0, 0, 0, 0, 0};

    while (file.get(next)) {
        switch (next) {
            case 'r':
                num = 0;
                list[0]++;
                break;
            case 'o':
                num = 1;
                list[1]++;
                break;
            case 'y':
                num = 2;
                list[2]++;
                break;
            case 'g':
                num = 3;
                list[3]++;
                break;
            case 'b':
                num = 4;
                list[4]++;
                break;
            case 'v':
                num = 5;
                list[5]++;
                break;
            default:
                continue;
        }
        int dist = ((num - cur) + 6) % 6;
        if (dist == 0) dist = 6;
        total += dist;
        cur = num;
    }

    long long total2 = 0;
    int current = 0;

    int order[6] = {0, 5, 4, 3, 2, 1};
    for (int target: order) {
        int count = list[target];
        if (count == 0) continue;
        int step = (target - current + 6) % 6;
        if (step == 0) step = 6;
        total2 += step;
        total2 += (count - 1) * 6LL;
        current = target;
    }

    cout << total << "\n";
    cout << total2 << '\n';

    return 0;
}