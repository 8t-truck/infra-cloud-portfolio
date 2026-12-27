#include <iostream>
#include <queue>
#include <algorithm>
#include <vector>

using namespace std;

int N;
int t;
int leftFishCnt;
int ateCnt;
int sharkSize;
int sc, sr;
int dc[4] = {-1, 0, 1, 0};
int dr[4] = {0, -1, 0, 1};
vector<vector<int>> board;
bool isntCallMommy = true;

bool isValid(int c, int r){
    return c<N&&c>-1&&r<N&&r>-1;
}

void bfs (int c, int r){
    vector<vector<int>> dist(N, vector<int>(N));
    vector<vector<bool>> visted(N, vector<bool>(N));
    queue<pair<int,int>> q;

    int acdis = 0;
    q.push({c, r});

    



    while(!q.empty()){
        int cc = q.front().first; int cr = q.front().second;
        visted[cc][cr] = true;
        q.pop();

        //검사영역
        if(board[cc][cr] != 0 && board[cc][cr]<sharkSize){

            priority_queue<pair<int,int>> pq;
            pq.push({cc,cr});
            
            board[cc][cr] = 0;
            ateCnt++;
            leftFishCnt--;
            t += dist[cc][cr];

            if(ateCnt == sharkSize){
                sharkSize++;
                ateCnt = 0;
            }
            sc = cc; sr = cr;
            // cout<<"먹었다";
            return;
        }

        //거리측정영역
        for(int i = 0; i<4; i++){
            int nc = cc + dc[i]; int nr = cr + dr[i];

            if(!isValid(nc, nr)) continue;
            if(visted[nc][nr]) continue;


            if(board[nc][nr]>sharkSize) continue;

            dist[nc][nr] = dist[cc][cr] + 1;   //dist timing
                
            q.push({nc, nr});
            visted[nc][nr] = true;
        }
    }

    isntCallMommy = false;
    return;
}

int main() {
    //initialize
    sharkSize = 2;
    cin>>N;
    board.resize(N,vector<int>(N));
    for(int i = 0;i<N;i++){
        for(int j = 0;j<N;j++){
            int t;
            cin>> t;
            board[i][j] = t;
            if(t == 9){
                sc = i; sr = j;board[i][j] = 0;
            }
            else if(t != 0){
                leftFishCnt++;
            }
        }
    }
    while(isntCallMommy){
        bfs(sc,sr);
    }
    cout<<t;
    return 0;
}
