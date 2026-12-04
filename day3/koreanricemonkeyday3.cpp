#include <iostream>
#include<fstream>
#include<vector>
#include<string>
#include<algorithm>

using namespace std;

int main(int argc, char* argv[]) {
    ifstream file(argc > 1 ? argv[1] : "koreanricemonkeyforest.txt");

    if (!file) {
        cerr << "Unable to open koreanricemonkeyforest.txt\n";
        return 1;
    }

    std::vector<std::string> grid;
    std::string line;
    while (std::getline(file, line)) {
        grid.push_back(line);
    }
    if (grid.empty() || grid[0].empty()) {
        cout << "0\n0\n";
        return 0;
    }

    int rows = static_cast<int>(grid.size());
    int cols = static_cast<int>(grid[0].size());

    //  Part 1 implementation
    /*
    std::vector<std::vector<int>> rowTrees(rows);
    std::vector<std::vector<int>> colTrees(cols);
    std::vector<std::vector<int>> diagTrees(rows + cols);

    for (int r = 0; r < rows; r++) {
        for (int c = 0; c < cols; c++) {
            if (grid[r][c] == '#') {
                rowTrees[r].push_back(c);
                colTrees[c].push_back(r);
                diagTrees[r - c + cols].push_back(r);
            }
        }
    }

    long long squares = 0;

    for (int r = 0; r < rows; r++) {
        const auto& rList = rowTrees[r];
        for (size_t i = 0; i < rList.size(); i++) {
            int c = rList[i];
            const auto& cList = colTrees[c];
            const auto& dList = diagTrees[r - c + cols];
            size_t j = std::lower_bound(cList.begin(), cList.end(), r) - cList.begin();
            size_t k = std::lower_bound(dList.begin(), dList.end(), r) - dList.begin();
            size_t rightCount = rList.size() - 1 - i;
            size_t downCount = cList.size() - 1 - j;
            size_t diagCount = dList.size() - 1 - k;

            if (rightCount == 0 || downCount == 0 || diagCount == 0) continue;

            int min = std::max({rList[i + 1] - c, cList[j + 1] - r, dList[k + 1] - r});
            int max = std::min({rList.back() - c, cList.back() - r, dList.back() - r});
            if (min > max) continue;

            if (rightCount <= downCount && rightCount <= diagCount) {
                for (size_t n = i + 1; n < rList.size(); n++) {
                    int d = rList[n] - c;
                    if (d < min) continue;
                    if (d > max) break;
                    if (grid[r + d][c] == '#' && grid[r + d][c + d] == '#') squares++;
                }
            } else if (downCount <= rightCount && downCount <= diagCount) {
                for (size_t n = j + 1; n < cList.size(); n++) {
                    int d = cList[n] - r;
                    if (d < min) continue;
                    if (d > max) break;
                    if (grid[r][c + d] == '#' && grid[r + d][c + d] == '#') squares++;
                }
            } else {
                for (size_t n = k + 1; n < dList.size(); n++) {
                    int d = dList[n] - r;
                    if (d < min) continue;
                    if (d > max) break;
                    if (grid[r][c + d] == '#' && grid[r + d][c] == '#') squares++;
                }
            }
        }
    }

    cout << squares << "\n";
    */

    //  Part 2 implementation, works for both parts.
    std::vector<std::vector<int>> nextTree(
        rows, vector<int>(cols + 1, cols)
    );
    for (int r = 0; r < rows; r++) {
        for (int c = cols- 1; c >= 0; c--) {
            nextTree[r][c] = grid[r][c] == '#' ? c : nextTree[r][c+1];
        }
    }

    long long squares1 = 0;
    long long squares2 = 0;

    for (int r1 = 0; r1 < rows; r1++) {
        for (int c1 = nextTree[r1][0]; c1 < cols; c1 = nextTree[r1][c1 + 1]) {
            int max_r2 = min(rows - 2, r1 + c1);
            for (int r2 = r1; r2 <= max_r2; r2++) {
                int dr = r2 - r1;
                int max_c2 = c1 + min(cols - 1 - c1, rows - 1 - r2);
                if (max_c2 <= c1) continue;
                for (int c2 = nextTree[r2][c1 + 1]; c2 <= max_c2; c2 = nextTree[r2][c2 + 1]) {
                    int dc = c2 - c1;
                    if (grid[r1 + dc][c1 - dr] == '#' && grid[r2 + dc][c2 - dr] == '#') {
                        squares2++;
                        if (dr == 0) squares1++;
                    }
                }
            }
        }
    }

    cout << squares1 << "\n";
    cout << squares2 << "\n";

    //  Old Part 2 implentation
    /*
    std::vector<std::vector<int>> rowTrees(rows);
    for (int r = 0; r < rows; r++) {
        for (int c = 0; c < cols; c++) {
            if (grid[r][c] =='#') {
                rowTrees[r].push_back(c);
            }
        }
    }

    long long squares1 = 0;
    long long squares2 = 0;

    for (int r1 = 0; r1 < rows; r1++) {
        for (int c1 : rowTrees[r1]) {
            int max_r2 = std::min(rows - 1, r1 + c1);
            for (int r2 = r1; r2 <= max_r2; r2++) {
                int r = r2 - r1;
                int max_c2 = std::min(cols - 1, (rows - 1 - r2) + c1);
                if (max_c2 <= c1) continue;
                const auto& r2_trees = rowTrees[r2];
                auto tree = std::upper_bound(r2_trees.begin(), r2_trees.end(), c1);
                for (; tree != r2_trees.end(); tree++) {
                    int c2 = *tree;
                    if (c2 > max_c2) break;
                    int c = c2 - c1;
                    int r3 = r1 + c;
                    int c3 = c1 - r;
                    int r4 = r2 + c;
                    int c4 = c2 - r;
                    if (grid[r3][c3] == '#' && grid[r4][c4] == '#') {
                        squares2++;
                        if (r == 0) squares1++;
                    }
                }
            }
        }
    }

    cout << squares1 << "\n";
    cout << squares2 << "\n";
    return 0;
    */
}