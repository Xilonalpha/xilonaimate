#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <tuple>
#include <vector>
using namespace std;
using u128=__uint128_t;
using i64=int64_t;
constexpr i64 Q=1LL<<43;
constexpr int N=11;
struct Graph{
 int id{}, first{}, C{8}, cap[12]{1}, a[12]{}, b[12]{}, low[12][12]{}, begin[12]{};
 int state[12]{};
 bool up[12]{}, pure[12]{}, different[12][12]{};
 long work{};
 vector<int> factors, perm;
 vector<array<int,3>> no_sum;
 static i64 ceiling(i64 x,int k){return k>=62?(x>0):(x+(1LL<<k)-1)>>k;}
 int arithmetic(int i,const int w[]) const {
  int j=a[i], k=b[i], wide=low[k][i], sep=low[j][k];
  if(w[j]<=0||w[k]<=0||wide>1)return 0;
  if(!up[i]&&wide==0)return w[j]+w[k];
  if(j==k)return max(w[k],2*w[k]-2);
  if(sep>=w[k])return 0;
  return w[j]+w[k]-sep-1;
 }
 bool necessary(const vector<int>& group) const {
  int i=group.front(),j=group.back(),size=group.size();
  if(begin[j]<i){
   int h[12];copy(cap,cap+12,h);
   h[j]=min(h[j],cap[i-1]*((1<<size)-1)*(1<<(j-i+1-size)));
   for(int t=j+1;t<=N;t++)h[t]=min(h[t],arithmetic(t,h));
   if(h[N]<=512)return true;
  }
  // Compute the size of the terminal expression where every selected
  // binomial is replaced by a single term. For each mask, preserve
  // the restoring factor, except one collision at the full mask.
  int bin[12]={}, weight[12][8]{};
  for(int t=0;t<size;t++)bin[group[t]]=1<<t;
  weight[0][0]=1;
  for(int t=1;t<=N;t++)for(int s=0;s<(1<<size);s++){
   if(!bin[t])weight[t][s]=weight[a[t]][s]+weight[b[t]][s];
   else if(s&bin[t])weight[t][s]=weight[a[t]][s^bin[t]];
  }
  int top=(1<<size)-1,total=0;
  for(int m=0;m<=top;m++)total+=weight[N][m]*((1<<__builtin_popcount(m))-(m==top));
  return total<=512;
 }
 void setup(){
  for(int i=1;i<=N;i++){
   up[i]=i==first||i==N;
   pure[i]=(a[i]==i-1&&b[i]==i-1);
   begin[i]=pure[i]?begin[i-1]:i;
   if(pure[i])factors.push_back(i);
  }
  for(int j=0;j<=N;j++)for(int t=j+1;t<=N;t++)
   for(int i=j+1;i<=t;i++)low[j][t]+=up[i]+(i>j+1&&pure[i]);
  for(int i:factors)for(int j:factors)if(i<j){
   different[i][j]=different[j][i]=necessary({i,j});
   for(int k:factors)if(j<k&&necessary({i,j,k}))no_sum.push_back({i,j,k});
  }
  perm=factors;
  int degrees[12]={};
  for(int i:factors){
   for(int j:factors)degrees[i]+=different[i][j]*2;
   for(auto T:no_sum)degrees[i]+=find(T.begin(),T.end(),i)!=T.end();
   degrees[i]+=up[i]+(i<first);
  }
  stable_sort(perm.begin(),perm.end(),[&](int i,int j){return degrees[i]>degrees[j];});
 }
 bool relax() const {
  i64 upper[12]={Q}, bottom[12]={Q};int w[12]={1};
  for(int t=1;t<=N;t++){
   int j=a[t],k=b[t],d=low[k][t];
   w[t]=min(cap[t],arithmetic(t,w));
   i64 newer=ceiling(upper[k],d), upper_t, lb=k==t-1?(bottom[k]>>up[t]):Q;
   if(pure[t]){
    int e=state[t];
    if(!e){
     int used=0;
     for(int i:factors)if(different[t][i]&&state[i]>0&&state[i]<C)used|=1<<state[i];
     e=1;while(e<C&&(used>>e&1))e++;
    }
    upper_t=ceiling(newer*((1LL<<e)+1),e);
    if(state[t]&&e<C)lb=(bottom[k]*((1LL<<e)+1))>>(e+up[t]);
    if(up[t]){if(w[k]<=e)return false;w[t]=min(w[t],2*w[k]-1-e);}
    u128 product=1;int free=1;
    for(int u=t;u>begin[t];u--){
     if(state[u]&&state[u]<C)product*=1+(1<<state[u]);
     else free*=2;
     int ones=__builtin_popcountll((uint64_t)product)+__builtin_popcountll((uint64_t)(product>>64));
     w[t]=min(w[t],w[u-1]*free*ones);
    }
   }else{
    i64 old=ceiling(upper[j],low[j][t]);
    if(j!=k)old=min(old,ceiling(upper[k],d+(k<N&&pure[k+1])));
    upper_t=old+newer;
   }
   if(w[t]<=0)return false;
   upper[t]=min(upper_t,2*Q-(w[t]<46?(2*Q>>w[t]):0));
   bottom[t]=max(Q,lb);
   if(upper[t]<bottom[t]||bottom[t]>=2*Q)return false;
  }
  return w[N]>512;
 }
 bool dfs(unsigned t){
  if(++work>500000)return true;
  if(!relax())return false;
  if(t==perm.size())return true;
  int j=perm[t];
  for(int i=1;i<=C;i++){
   if(i<C&&any_of(factors.begin(),factors.end(),[&](int k){return different[j][k]&&state[k]==i;}))continue;
   state[j]=i;
   bool good=true;
   for(auto T:no_sum){
    int e0=state[T[0]],e1=state[T[1]],e2=state[T[2]];
    if(min({e0,e1,e2})<=0||max({e0,e1,e2})>=C)continue;
    int m=max({e0,e1,e2});
    if(e0+e1+e2==m+m){good=false;break;}
   }
   if(good&&dfs(t+1))return true;
  }
  state[j]=0;return false;
 }
};
int main(int argc,char**argv){
 int id,first;while(cin>>id>>first){
  Graph g;g.id=id;g.first=first;
  if(argc>1)g.C=stoi(argv[1]);
  for(int i=1;i<=N;i++){cin>>g.a[i]>>g.b[i];if(g.a[i]>g.b[i])swap(g.a[i],g.b[i]);}
  for(int i=1;i<=N;i++)cin>>g.cap[i];
  g.setup();
  bool rejected=!g.dfs(0);
  cout<<g.id<<' '<<rejected<<' '<<g.work<<"\n";
 }
}
