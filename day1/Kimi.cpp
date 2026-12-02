#include <iostream>
#include <cstdio>
#include <vector>

long long solution(const std::vector<std::vector<int>> &occurences, bool descending);
std::vector<int> countByID(const std::vector<int> &nums);
std::vector<std::vector<int>> countByOccurences(const std::vector<int> &count, int maxOccurences);
long long productTopThree(const std::vector<std::vector<int>> &occurences, bool descending);

int main() {
    if (!freopen("numbers.txt", "r", stdin)) {
        std::cerr << "Failed to open numbers.txt" << std::endl;
        return 1;
    }
    std::vector<int> nums;
    while (true) {
        int num;
        if (std::cin >> num) {
            nums.push_back(num);
        } else {
            break;
        }
    }

    std::vector<std::vector<int>> occurences = countByOccurences(countByID(nums), nums.size());
    std::cout << solution(occurences, true) << std::endl << solution(occurences, false) << std::endl;
}

long long solution(const std::vector<std::vector<int>> &occurences, bool descending) {
    return productTopThree(occurences, descending);
}

std::vector<int> countByID(const std::vector<int> &nums) {
    int maxID = -1000;
    for (int num : nums) {
        if (num > maxID) {
            maxID = num;
        }
    }

    std::vector<int> count(maxID + 1, 0);
    for (int num : nums) {
        count[num]++;
    }
    return count;
}

std::vector<std::vector<int>> countByOccurences(const std::vector<int> &count, int maxOccurences) {
    std::vector<std::vector<int>> occurences(maxOccurences + 1);
    for (int i = 0; i < count.size(); i++) {
        if (count[i] > 0) {
            occurences[count[i]].push_back(i);
        }
    }
    return occurences;
}

long long productTopThree(const std::vector<std::vector<int>> &occurences, bool descending) {
    std::vector<int> topThree;

    for (int i = 0; i < occurences.size() && topThree.size() < 3; i++) {
        int index = descending ? occurences.size() - 1 - i : i;
        if (occurences[index].size() > 0) {
            for (int j = 0; j < occurences[index].size() && topThree.size() < 3; j++) {
                topThree.push_back(occurences[index][j]);
            }
        }
    }

    long long product = 1;
    for (int num : topThree) {
        product *= num;
    }
    return product;
}