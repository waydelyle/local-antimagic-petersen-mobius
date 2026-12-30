// Targeted small searches. Uses search.cpp's exact fixed-weight recursion.
#define main bounded_main
#include "search.cpp"
#undef main
int main(int argc,char**argv){
    if(argc!=3)return 2;
    n=stoi(argv[1]);k=(n==4?1:2);N=2*n;int q=stoi(argv[2]);
    if(!((n==5&&(q==3||q==4))||((n==6||n==4)&&q==4)))return 2;
    for(int i=0;i<n;i++){add(i,(i+1)%n);add(n+i,n+(i+k)%n);add(i,n+i);}
    stop=1000000000;
    fill_n(color,N,-1);
    auto assign=[&](auto&& self,int v,int distinct)->bool{
        if(v<N){
            for(int c=0;c<min(distinct+1,q);c++){
                bool ok=true;for(int i:adj[v])if(color[other(i,v)]==c)ok=false;
                if(!ok)continue;
                color[v]=c;
                if(self(self,v+1,max(distinct,c+1)))return true;
                color[v]=-1;
            }
            return false;
        }
        if(distinct!=q)return false;
        int cnt[4]={};for(int i=0;i<N;i++)cnt[color[i]]++;
        int val[4]={};
        auto weights=[&](auto&& rec,int j,int r)->bool{
            if(j==q){
                if(r)return false;
                for(int i=0;i<N;i++)goal[i]=val[color[i]];
                return dfs(((1ULL<<m)-1)<<1,(1ULL<<m)-1);
            }
            int a=q==3?6:m+4,b=q==3?3*m-3:2*m;
            for(int s=a;s<=b;s++){
                if(find(val,val+j,s)!=val+j)continue;
                val[j]=s;
                if(rec(rec,j+1,r-s*cnt[j]))return true;
            }
            return false;
        };
        return weights(weights,0,m*(m+1));
    };
    bool found=assign(assign,0,0);
    cerr<<"nodes="<<nodes<<" found="<<found<<'\n';
    if(!found)return 1;
    cout<<"u,v,label\n";
    for(int i=0;i<m;i++){
        auto [a,b]=E[i];cout<<min(a,b)<<','<<max(a,b)<<','<<lab[i]<<'\n';
    }
}
