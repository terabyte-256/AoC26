#include <iostream>
#include<fstream>
#include<vector>
#include<string>
#include<algorithm>

using namespace std;

constexpr int MOD = 998244353;
constexpr int ROOT = 3;


int modPow(int a, int e) {
    long long result = 1;
    while (e > 0) {
        if (e & 1) result = result * a % MOD;
        a = 1LL * a * a % MOD;
        e >>= 1;
    }
    return static_cast<int>(result);
}

void ntt(vector<int>& a, bool inverse) {
    int n = a.size();
    for (int i = 1, j = 0; i < n; i++) {
        int bit = n >> 1;
        while (j & bit) {
            j ^= bit;
            bit >>= 1;
        }

        j ^= bit;
        if (i < j) swap(a[i], a[j]);
    }
    for (int len = 2; len <= n; len <<= 1) {
        int root = modPow(ROOT, (MOD - 1) / len);
        if (inverse) root = modPow(root, MOD - 2);
        for (int i = 0; i < n; i+= len) {
            long long w = 1;
            for (int j = 0; j < len / 2; j++) {
                int u = a[i + j];
                int v = w * a[i + j + len / 2] % MOD;
                int sum = u + v;
                if (sum >= MOD) sum -= MOD;
                int diff = u - v;
                if (diff < 0) diff += MOD;
                a[i + j] = sum;
                a[i + j + len / 2] = diff;
                w = w * root % MOD;
            }
        }
    }
    
    if (inverse) {
        int invN = modPow(n, MOD - 2);
        for (int& v : a) {
            v = 1LL * v * invN % MOD;
        }
    }
}

int minPeriod(const string& s) {
    if (s.size() > (1u << 22)) throw length_error("Barcode exceeds maximum NTT length");

    int n = s.size();
    if (n <= 1) return n;

    int L = 1;
    while (L < 2 * n - 1) {
        L <<= 1;
    }

    vector<int> m(L), x(L), q(L), score(L);

    const string colors = "roygbv";
    for (int i = 0; i < n; i++) {
        if (s[i] == '?') continue;
        m[i] = 1;
        x[i] = static_cast<int>(colors.find(s[i])) + 1;
        q[i] = x[i] * x[i];
    }

    ntt(m, false);
    ntt(x, false);
    ntt(q, false);
    for (int i = 0; i < L; i++) {
        int j = (L - i) & (L - 1);
        long long t = 1LL * q[i] * m[j] + 1LL * m[i] * q[j] - 2LL * x[i] * x[j];
        score[i] = (t % MOD + MOD) % MOD;
    }
    ntt(score, true);

    for (int p = 1; p <= n; p++) {
        bool valid = true;
        for (int d = p; d < n; d+= p) {
            if (score[d] != 0) {
                valid = false;
                break;
            }
        }
        if (valid) return p;
    }
    return n;
}

int main(int argc, char* argv[]) {
    ifstream input("koreanricemonkeybarcodes.txt");

    if (!input) {
        cerr << "Unable to open koreanricemonkeybarcodes.txt\n";
        return 1;
    }

    long long total = 0;
    string barcode, barcode2;
    
    while(input >> barcode) {
        total += minPeriod(barcode);
        barcode2 += barcode;
    }

    cout << total << '\n';
    cout << minPeriod(barcode2) << '\n';
    return 0;
}