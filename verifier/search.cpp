// C++20. Bounded search for positive certificates only. No inference from failure.
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <iostream>
#include <random>
#include <utility>
#include <vector>
using namespace std;
using Mask=uint64_t;
int n,k,N,m,deg[44],adj[44][3],color[44],goal[44],lab[64],side[44],orderV[44];
pair<int,int> E[64];
mt19937 rng;
long long nodes=0,stop;
void add(int a,int b){
    E[m]={a,b};adj[a][deg[a]++]=m;adj[b][deg[b]++]=m++;
}
int other(int i,int a){return E[i].first^E[i].second^a;}
bool paint(int t) {
    if(t==N)return true;
    int v=orderV[t],ok=7;
    for(int i:adj[v])if(color[other(i,v)]>=0)ok&=~(1<<color[other(i,v)]);
    int x=rng()%3,step=1+rng()%2;
    for(int j=0;j<3;j++,x=(x+step)%3)if(ok>>x&1){
        color[v]=x;if(paint(t+1))return true;
    }
    color[v]=-1;return false;
}
bool dfs(Mask avail,Mask rev){
    if(!avail)return true;
    if(++nodes>stop)return false;
    int best=200,edge=-1; Mask domain=0;
    for(int v=0;v<N;v++){
        int d=0,e=0,s=goal[v];
        for(int i:adj[v])if(!lab[i]){d++;e=i;}else s-=lab[i];
        if(!d){if(s)return false;continue;}
        if(d==3&&edge>=0)continue;
        Mask a=avail;
        if(d==1){
            if(s<1||s>m)return false;
            a &= 1ULL<<s;
        }else if(d==2){
            if(s<3||s>2*m-1)return false;
            int z=s-m;
            a &= z<0 ? rev>>(-z) : rev<<z;
            if(s%2==0)a&=~(1ULL<<(s/2));
        }
        if(!a)return false;
        int score=popcount(a)+(d==1?0:d==2?2:80);
        if(score<best){best=score;edge=e;domain=a;}
    }
    while(domain&&nodes<stop){
        int x=countr_zero(domain);domain&=domain-1;
        lab[edge]=x;
        if(dfs(avail^(1ULL<<x),rev^(1ULL<<(m-x))))return true;
        lab[edge]=0;
    }
    return false;
}
int main(int argc,char**argv){
    if(argc!=6)return 2;
    char type=argv[1][0]; n=stoi(argv[2]); k=stoi(argv[3]); long long limit=stoll(argv[4]);rng.seed(stoul(argv[5]));
    if(n<3||n>20||!(type=='P'?(k>0&&2*k<n):(type=='M'&&k==0)))return 2;
    N=2*n;
    if(type=='P')for(int i=0;i<n;i++){add(i,(i+1)%n);add(n+i,n+(i+k)%n);add(i,n+i);}
    else{for(int i=0;i<N;i++)add(i,(i+1)%N);for(int i=0;i<n;i++)add(i,n+i);}
    bool bip=true;int tail=1;side[0]=1;
    for(int a=0;a<tail;a++){
        int v=orderV[a];
        for(int i:adj[v]){int w=other(i,v);if(!side[w]){side[w]=-side[v];orderV[tail++]=w;}
            if(side[w]==side[v])bip=false;}
    }
    long long trials=0;
    while(nodes<limit && ++trials<=200000){
        fill_n(color,N,-1);paint(0);
        int f[3]={},g[3]={};for(int v=0;v<N;v++){f[color[v]]++;g[color[v]]+=side[v];}
        if(!f[0]||!f[1]||!f[2])continue;
        vector<array<int,3>> pool;
        for(int x=m;x<=2*m+2;x++)for(int y=m;y<=2*m+2;y++){
            int r=m*(m+1)-f[0]*x-f[1]*y;
            if(r%f[2])continue;
            int z=r/f[2];if(z<m||z>2*m+2||x==y||y==z||x==z)continue;
            if(bip&&g[0]*x+g[1]*y+g[2]*z)continue;
            pool.push_back({x,y,z});
        }
        if(pool.empty())continue;
        auto s=pool[rng()%pool.size()];
        for(int v=0;v<N;v++)goal[v]=s[color[v]];
        stop=min(limit,nodes+30000);
        if(dfs(((1ULL<<m)-1)<<1,(1ULL<<m)-1)){
            cout<<"u,v,label\n";
            for(int i=0;i<m;i++){
                auto [a,b]=E[i];cout<<min(a,b)<<','<<max(a,b)<<','<<lab[i]<<'\n';
            }
            cerr<<"found nodes="<<nodes<<" trials="<<trials<<'\n';return 0;
        }
    }
    cerr<<"unknown nodes="<<nodes<<" trials="<<trials<<'\n';return 1;
}
