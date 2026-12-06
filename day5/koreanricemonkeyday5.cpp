#include <iostream>
#include <fstream>
#include <vector>
#include <string>
#include <unordered_set>
#include <sstream>

using namespace std;

static unordered_set<long long> visited = {0};
static long long visitedTotal = 0;

void helper(int cycle, const vector<long long>& nums,
            const vector<string>& tokens) {

    if (cycle == 0) return;

    vector<long long> nextNums;
    unordered_set<long long> numsListed;

    for (long long num : nums) {
        for (const string& tok : tokens) {
            long long newNum = num;

            if (tok[0] == '*') {
                newNum = num * stoll(tok.substr(1));

            } else if (tok[0] == '/') {
                newNum = num / stoll(tok.substr(1));

            } else if (tok == "oct") {
                ostringstream ss;
                ss << oct << num;
                newNum = stoll(ss.str());

            } else if (tok == "bksp") {
                newNum = num / 10;

            } else if (tok.find("->") != string::npos) {
                size_t arrow = tok.find("->");

                string from = tok.substr(0, arrow);
                string to = tok.substr(arrow + 2);
                string s = to_string(num);

                size_t pos = 0;
                while ((pos = s.find(from, pos)) != string::npos) {
                    s.replace(pos, from.size(), to);
                    pos += to.size();
                }

                newNum = stoll(s);

            } else {
                newNum = stoll(to_string(num) + tok);
            }

            if (numsListed.insert(newNum).second) {
                nextNums.push_back(newNum);
            }

            if (visited.insert(newNum).second) {
                visitedTotal += newNum;
            }
        }
    }

    helper(cycle - 1, nextNums, tokens);
}

int main(int argc, char* argv[]) {
    ifstream file(argc > 1 ? argv[1] :
                  "koreanricemonkeymicrowave.txt");

    if (!file) {
        cerr << "Unable to open input file\n";
        return 1;
    }

    string line;
    vector<string> tokens;

    while (getline(file, line)) {
        size_t pos = 0;

        while ((pos = line.find('[', pos)) != string::npos) {
            size_t end = line.find(']', pos + 1);

            if (end == string::npos) break;

            tokens.push_back(line.substr(pos + 1, end - pos - 1));
            pos = end + 1;
        }
    }

    vector<long long> nums = {0};
    int cycle = 3;

    helper(cycle, nums, tokens);

    cout << visitedTotal << endl;
}