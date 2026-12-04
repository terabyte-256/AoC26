#include <iostream>
#include <cstdio>
#include <vector>
#include <string>
#include <utility>

using namespace std;

struct Point {
    int r, c;
};

pair<long long, long long> countSquares(const vector<string>& grid);

int main() {
    freopen("input.txt", "r", stdin);

    ios_base::sync_with_stdio(false);
    cin.tie(nullptr);

    vector<string> grid;
    string row;
    while (cin >> row) {
        grid.push_back(row);
    }

    pair<long long, long long> result = countSquares(grid);
    cout << result.first << "\n" << result.first + result.second << "\n";

    return 0;
}

pair<long long, long long> countSquares(const vector<string>& grid) {
    int rows = grid.size();
    if (rows == 0) return {0, 0};
    int cols = grid[0].size();

    vector<uint8_t> hasTree(rows * cols, 0);
    vector<Point> trees;
    trees.reserve(2500);

    for (int r = 0; r < rows; ++r) {
        for (int c = 0; c < cols; ++c) {
            if (grid[r][c] == '#') {
                hasTree[r * cols + c] = 1;
                trees.push_back({r, c});
            }
        }
    }

    long long regular = 0, diagonal = 0;
    int k = trees.size();

    for (int i = 0; i < k; ++i) {
        int r1 = trees[i].r;
        int c1 = trees[i].c;

        for (int j = i + 1; j < k; ++j) {
            int r2 = trees[j].r;
            int dr = r2 - r1;
            if (dr >= cols) { break; }

            int c2 = trees[j].c;
            int dc = c2 - c1;
            if (dr == 0 || dc < 0) { continue; }

            int r3 = r1 + dc, c3 = c1 - dr;
            int r4 = r2 + dc, c4 = c2 - dr;

            if (r4 < rows && c3 >= 0) {
                if (hasTree[r3 * cols + c3] && hasTree[r4 * cols + c4]) {
                    if (dc == 0) regular++;
                    else diagonal++;
                }
            }
        }
    }
    return {regular, diagonal};
}
