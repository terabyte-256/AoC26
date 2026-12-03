#include <iostream>
#include <fstream>
#include <string>
#include <array>

using namespace std;

long long getDistance(const string& program, const array<array<int, 128>, 128>& distance);
string rearrangeColors(const string& program, const string& b);

int main() {
    ifstream fin("numbers.txt");
    if (!fin) { cerr << "Failed to open numbers.txt\n"; return 1; }
    string program;
    if (!(fin >> program)) { cerr << "No input..?\n"; return 1; }

    fin.close();

    const string a = "roygbv";
    array<array<int, 128>, 128> dist{};  // 2D array that uses ASCII values as indices
    for (size_t i = 0; i < a.size(); i++) {
        char start = a[i];
        for (size_t j = i + 1; j < a.size(); j++) {
            dist[start][a[j]] = j - i;
        }
        for (size_t j = 0; j <= i; j++) {
            dist[start][a[j]] = (6 - i) + j;
        }
    }

    const string b = "rvbgyo";

    cout << getDistance(program, dist) << '\n';
    cout << getDistance(rearrangeColors(program, b), dist) << '\n';

    return 0;
}

long long getDistance(const string& program, const array<array<int, 128>, 128>& distance) {
    long long totalDistance = 0;
    char currentColor = 'r';
    for (char nextColor : program) {
        totalDistance += distance[currentColor][nextColor];
        currentColor = nextColor;
    }
    return totalDistance;
}

string rearrangeColors(const string& program, const string& b) {
    array<size_t, 128> colorCount{};
    for (char c : program) {
        colorCount[c]++;
    }

    string result;
    result.reserve(program.size());
    for (char color : b) {
        result.append(colorCount[color], color);
    }
    return result;
}
