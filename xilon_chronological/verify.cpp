#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <map>
#include <stdexcept>
using namespace std;
using I=__uint128_t;
constexpr I U=I(1)<<100;
constexpr int N=11;
int bits(I x){return __builtin_popcountll(uint64_t(x))+__builtin_popcountll(uint64_t(x>>64));}
int size(I x){return x? (x>>64 ? 128-__builtin_clzll(uint64_t(x>>64)) : 64-__builtin_clzll(uint64_t(x))):0;}
I upshift(I x,int e){return e>=127?(x!=0):(x>>e)+((x&((I(1)<<e)-1))!=0);}
using Expr=map<unsigned,I>;
struct Trial {
  int p[12]{}, upperWeight[12]{}, w[12]{1}, e[12]{};
  bool rise[12]{}, pure[12]{};
  I lo[12]{U},hi[12]{U};
  Expr f[12];
  int cut=7,target=513;
  long budget=1000000, calls=0;
  bool exhausted=false;
  bool can_extend(int k){
    int g[12];copy(w,w+k+1,g);
    for(int i=k+1;i<=N;i++) {
      int old=p[i], late=i-1, d=0;
      for(int j=old+1;j<=late;j++)d+=rise[j]+(j>old+1&&pure[j]?(j<=k?e[j]:1):0);
      if(pure[i])d=1;
      if(rise[i]&&d>=g[late])return false;
      g[i]=min(upperWeight[i],g[old]+g[late]-(rise[i]?d+1:0));
      if(g[i]<=0)return false;
    }
    return g[N]>=target;
  }
  bool visit(int i){
    if(++calls>budget){exhausted=true;return true;}
    if(!can_extend(i-1))return false;
    if(i>N)return true;
    const int old=p[i],late=i-1, roll=rise[i];
    int minGap=pure[i]?1:0;
    for(int j=old+1;j<=late;j++)minGap+=rise[j]+(j>old+1&&pure[j]?e[j]:0);
    for(int choice=minGap;choice<=max(minGap,cut);choice++){
      const bool tail=choice>=cut;
      if(roll&&choice>=w[late])break;
      if(choice==0&&old!=late&&lo[old]>=hi[late])continue;
      if(roll&&hi[late]+upshift(hi[old],choice)<2*U)break;
      Expr z;
      auto add=[&](const Expr& a,int shift,unsigned mask){
        for(auto [key,term]:a){
          if(shift>=127||(term&((I(1)<<shift)-1)))throw logic_error("inexact coefficient");
          z[key|mask]+=term>>shift;
        }
      };
      add(f[late],roll,0);
      add(f[old],roll+(tail?0:choice),tail?(1u<<i):0);
      e[i]=choice;
      I lower=0,upper=0;
      int count=0;
      for(const auto &[key,term]:z) {
        count+=bits(term);if(!key)lower=term;
        int shift=0;
        for(unsigned b=key;b;b&=b-1)shift+=e[__builtin_ctz(b)];
        upper+=upshift(term,shift);
      }
      const int cap=min({count,upperWeight[i],w[old]+w[late]-(roll?choice+1:0)});
      if(cap<=0 || lower>=2*U || upper<U)continue;
      if(cap<=101)upper=min(upper,2*U-(U>>(cap-1)));
      if(upper<max(U,lower))continue;
      w[i]=cap;lo[i]=max(U,lower);hi[i]=upper;f[i]=move(z);
      if(visit(i+1))return true;
    }
    return false;
  }
};
int main(int argc,char**argv){
  int id,level;
  while(cin>>id>>level){
    Trial t;
    if(argc>1)t.cut=stoi(argv[1]);
    if(argc>2)t.budget=stol(argv[2]);
    if(argc>3)t.target=stoi(argv[3]);
    if(t.cut<2||t.cut>9||t.budget<=0)throw invalid_argument("bounds");
    t.rise[level]=t.rise[N]=true;t.f[0][0]=U;
    bool supported=true;
    for(int i=1;i<=N;i++){
      int a,b;cin>>a>>b;t.p[i]=min(a,b);t.pure[i]=a==b;
      supported &= max(a,b)==i-1 && t.p[i]>=0;
    }
    for(int i=1;i<=N;i++)cin>>t.upperWeight[i];
    int outcome=supported?!t.visit(1):0;
    cout<<id<<' '<<outcome<<' '<<t.calls<<' '<<t.exhausted<<endl;
  }
}
