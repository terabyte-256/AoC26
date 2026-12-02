#include <iostream>
#include<fstream>
#include<unordered_map>
#include<vector>
#include<algorithm>

using namespace std;

int main(int argc, char* argv[]) {
    ifstream file(argc > 1 ? argv[1] : "koreanricemonkeynumbers.txt");

    if (!file) {
        cerr << "Unable to open koreanricemonkeynumbers.txt\n";
        return 1;
    }

    unordered_map<long long, int> counts;
    counts.reserve(500);

    long long num;
    while (file >> num) {
        ++counts[num];
    }

    vector<pair<long long, int>> idList(
        counts.begin(), counts.end()
    );

    if (idList.size() < 3) {
        cerr << "Expected six distinct IDs\n";
        return 1;
    }

    sort(idList.begin(), idList.end(),
        [](const auto& a, const auto& b) {
            return a.second > b.second;
        });

        int n = idList.size();
    
        long long part1 = idList[0].first * idList[1].first * idList[2].first;

        long long part2 = idList[n - 1].first * idList[n - 2].first * 
                idList[n-3].first;

        cout << part1 << '\n';
        cout << part2 << '\n';

        return 0;
}