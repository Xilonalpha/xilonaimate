#include <algorithm>
#include <array>
#include <map>
#include <gmpxx.h>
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
 bool use_mask{},use_symbol{},all_sources{},use_dynamic{};
 map<unsigned,int> formal[12];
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
  formal[0][0]=1;
  for(int t=1;t<=N;t++){
   if(pure[t])for(auto [m,v]:formal[a[t]])formal[t][m|(1u<<t)]+=v;
   else{
    formal[t]=formal[a[t]];
    for(auto [m,v]:formal[b[t]])formal[t][m]+=v;
   }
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
  int D[12][12]={}, chosen[12]={};
  for(int t:factors){
   if(state[t])chosen[t]=state[t];
   else{
    int used=0;
    for(int i:factors)if(different[t][i]&&state[i]>0&&state[i]<C)used|=1<<state[i];
    int e=1;while(e<C&&(used>>e&1))e++;
    chosen[t]=e;
   }
  }
  for(int a=0;a<N;a++)for(int b=a+1;b<=N;b++){
   D[a][b]=low[a][b];
   if(use_dynamic)for(int j=a+2;j<=b;j++)if(pure[j])D[a][b]+=chosen[j]-1;
  }
  for(int t=1;t<=N;t++){
   int j=a[t],k=b[t],d=D[k][t];
   if(d>1)return false;
   int h=w[j]+w[k];
   if(up[t]||d==1){
    if(j==k)h=max(w[k],h-2);
    else if(D[j][k]>=w[k])return false;
    else h-=D[j][k]+1;
   }
   w[t]=min(cap[t],h);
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
    i64 old=ceiling(upper[j],D[j][t]);
    if(j!=k)old=min(old,ceiling(upper[k],d+(k<N&&pure[k+1]?(use_dynamic?chosen[k+1]:1):0)));
    upper_t=old+newer;
   }
   if(use_mask){
    int wmax=0;
    for(auto [mask,mult]:formal[t]){
     u128 P=1;int tails=0;
     for(unsigned m=mask;m;m&=m-1){
      int e=state[__builtin_ctz(m)];
      if(e>0&&e<C)P*=1+(1<<e);
      else tails++;
     }
     wmax+=mult*((__builtin_popcountll((uint64_t)P)+__builtin_popcountll((uint64_t)(P>>64)))<<tails);
    }
    w[t]=min(w[t],wmax);
   }
   if(w[t]<=0)return false;
   upper[t]=min(upper_t,2*Q-(w[t]<46?(2*Q>>w[t]):0));
   bottom[t]=max(Q,lb);
   if(upper[t]<bottom[t]||bottom[t]>=2*Q)return false;
  }
  return w[N]>512;
 }
 bool exact_mixed(){
  vector<int> nodes;
  for(int j=1;j<=N;j++){
   if(!all_sources&&b[j]!=j-1)return true; // outside the latest-operand family
   if(!pure[j])nodes.push_back(j);
  }
  // Rational integers with a common dyadic scale. Each group is
  // a coefficient of a product of abstract long-shift variables.
  const mpz_class baseline=mpz_class(1)<<100;
  const mpz_class high=baseline*2;
  int mixed[12], rolls[12]={};fill(mixed,mixed+12,-1);
  auto can=[&](){
   array<map<int,mpz_class>,12> exp;
   exp[0][0]=baseline;
   mpz_class U[12]={baseline},L[12]={baseline};
   int least[12]={},ww[12]={1};
   for(int j=1;j<=N;j++){
    int src=a[j],newer=b[j],d=rolls[j];
    bool exact=pure[j]?state[j]<C:mixed[j]>=0&&mixed[j]<7;
    int lower=pure[j]?state[j]:max(low[src][newer],mixed[j]);
    if(d&&lower>=ww[newer])return false;
    if(!pure[j]&&exact&&!lower&&src!=newer&&L[src]>=U[newer])return false;
    least[j]=lower;
    for(auto& [key,term]:exp[newer])exp[j][key]+=term>>d;
    for(auto& [key,term]:exp[src]){
     if(exact)exp[j][key]+=term>>(lower+d);
     else exp[j][key|(1<<j)]+=term>>d;
    }
    int w=0;
    for(auto &[key,term]:exp[j]){
     int power=0;
     for(int bit=1;bit<=j;bit++)if(key&(1<<bit))power+=least[bit];
     mpz_class ceil;
     mpz_cdiv_q_2exp(ceil.get_mpz_t(),term.get_mpz_t(),power);
     U[j]+=ceil;
     if(!key)L[j]=term;
     w+=mpz_popcount(term.get_mpz_t());
    }
    if(U[j]<baseline||L[j]>=high||(all_sources&&!up[j]&&U[j]<=L[j-1]))return false;
    ww[j]=min({w,cap[j],ww[newer]+ww[src]-(d?lower+1:0)});
    if(ww[j]<=0)return false;
   }
   return ww[N]>512;
  };
  auto walk=[&](auto &fn,unsigned k)->bool{
   if(++work>500000)return true;
   if(!can())return false;
   if(k==nodes.size())return true;
   int t=nodes[k];
   for(int d=min(7,low[a[t]][b[t]]);d<=7;d++){
    mixed[t]=d;if(fn(fn,k+1))return true;
   }
   mixed[t]=-1;return false;
  };
  auto rises=[&](auto &fn,int t)->bool{
   if(t>N)return walk(walk,0);
   if(b[t]==t-1){rolls[t]=up[t];return fn(fn,t+1);}
   for(int d=max(int(up[t]),low[b[t]][t]);d<=1;d++){
    rolls[t]=d;
    if(fn(fn,t+1))return true;
   }
   return false;
  };
  return rises(rises,1);
 }
 bool dfs(unsigned t){
  if(++work>500000)return true;
  if(!relax())return false;
  if(t==perm.size())return !use_symbol||exact_mixed();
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
  if(argc>2){g.use_dynamic=string(argv[2])=="dynamic";g.use_mask=string(argv[2])=="masks";g.all_sources=string(argv[2])=="all";g.use_symbol=g.all_sources||string(argv[2])=="symbolic";}
  for(int i=1;i<=N;i++){cin>>g.a[i]>>g.b[i];if(g.a[i]>g.b[i])swap(g.a[i],g.b[i]);}
  for(int i=1;i<=N;i++)cin>>g.cap[i];
  g.setup();
  bool rejected=!g.dfs(0);
  cout<<g.id<<' '<<rejected<<' '<<g.work<<"\n";
 }
}
