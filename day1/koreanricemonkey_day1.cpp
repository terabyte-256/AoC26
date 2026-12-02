#include <iostream>
#include<fstream>
#include<unordered_map>
#include<vector>
#include<algorithm>

using namespace std;

int main(int argc, char* argv[]) {
    ifstreamfile(argc > 1 ? argv[1] : "numbers.txt");

    if (!file) {
        cerr << "Unable to open numbers.txt\n";
        return 1;
    }

    unordered_map<long long, int> counts;
    counts.reserve(6);

    long long num;
    while (file >> num) {
        ++counts[num];
    }

    vector<pair<long long, int>> idList(
        counts.begin(), counts.end()
    );

    if (idList.size() != 6) {
        cerr << "Expected six distinct IDs\n";
        return 1;
    }

    sorts (ids.begin(), ids.end(),
        [](const auto& a, const auto& b) {
            return a.second > b.second;
        });
    
        long long part1 = ids[0].first * ids[1].first * ids[2].first;

        cout << part1 << '\n';

        return 0;
}