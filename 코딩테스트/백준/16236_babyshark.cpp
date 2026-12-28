#include <iostream>
#include <queue>
#include <vector>
#include <algorithm>

using namespace std;

int N;
int t;
int leftFishCnt;
int ateCnt;
int sharkSize = 2;
int sc, sr;
int dc[4] = {-1, 0, 1, 0};
int dr[4] = {0, -1, 0, 1};
vector<vector<int>> board;

bool verify(int c, int r, vector<vector<bool>> &visted){
    return c<N&&c>-1&&r<N&&r>-1&&!visted[c][r];
}

bool bfs(int c, int r){
    vector<vector<int>> dist(N, vector<int>(N));
    vector<vector<bool>> visted(N, vector<bool>(N));
    queue<pair<int, int>> q;
    priority_queue<tuple<int, int, int>> pq;

    q.push({c, r});
    
    while(!q.empty()){
        auto [tc, tr] = q.front();
        int cc = tc; int cr = tr;
        visted[cc][cr] = true;
        q.pop();
        //먹을 물고기 후보(현재 위치에서)
        if(board[cc][cr] < sharkSize && board[cc][cr] != 0){
            pq.push({-1 * dist[cc][cr], -1 * cc, -1 * cr});
        }

        for(int i = 0; i < 4; i++){
            int nc = cc + dc[i];
            int nr = cr + dr[i];

            if(!verify(nc, nr, visted)) continue;
            if(board[nc][nr] > sharkSize) continue;

            q.push({nc, nr});
            visted[nc][nr] = true;
            dist[nc][nr] = dist[cc][cr] + 1;
        }
    }

    if(pq.empty()){
        return false;
    }
    else{
        auto [d, c, r] = pq.top();
        c *= -1; r *= -1; d *= -1;
        sc = c; sr = r;
        board[c][r] = 0;
        ateCnt++;
        leftFishCnt--;
        if(sharkSize == ateCnt){
            sharkSize++;
            ateCnt = 0;
        }
        t += dist[c][r];
        return true;
    }
}
int main (void){
    cin >> N;
    board.resize(N, vector<int>(N, 0));
    for(int i = 0; i < N; i++){
        for(int j = 0; j < N; j++){
            int t;cin>>t;
            if(t == 9){
                sc = i; sr = j;
                board[i][j] = 0;
            }
            else if(t != 0){
                leftFishCnt++;
                board[i][j] = t;
            }
        }
    }

    while(bfs(sc, sr)){}
    cout << t;

    return 0;
}