#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <limits>
#include <map>
#include <gmpxx.h>
#include <stdexcept>
using namespace std;
using Z=__uint128_t;
constexpr int N=11, INF=100000;
constexpr Z U=Z(1)<<100;
struct Bounds {
 int d[12][12];
 Bounds(){for(int i=0;i<12;i++)for(int j=0;j<12;j++)d[i][j]=(i==j?0:INF);}
 // d[i][j] bounds L_j-L_i above.
 bool add(int i,int j,int w) {
  if(w>=d[i][j])return true;
  if(d[j][i]!=INF&&d[j][i]+w<0)return false;
  int pre[12],post[12];
  for(int x=0;x<12;x++){pre[x]=d[x][i];post[x]=d[j][x];}
  for(int x=0;x<12;x++)if(pre[x]!=INF)
   for(int y=0;y<12;y++)if(post[y]!=INF)d[x][y]=min(d[x][y],pre[x]+w+post[y]);
  return true;
 }
};
struct Node {map<unsigned,Z> term; Z low{},high{}; int weight{};};
int pc(Z a){return __builtin_popcountll(uint64_t(a))+__builtin_popcountll(uint64_t(a>>64));}
Z ceil_shift(Z a,int x){return x>=127?(a!=0):(a>>x)+((a&((Z(1)<<x)-1))!=0);}
struct Job{
 int a[12]{},b[12]{},rise[12]{},R[12]{},mul[12]{};
 int cut=7,target=513; long visits=0,budget=150000;bool timed=false;
 bool use_geom=true;
 Node x[12];
 bool fresh(int i,const Bounds& D) {
  int w[12];for(int j=0;j<i;j++)w[j]=x[j].weight;
  for(int j=i;j<=N;j++){
   int q=b[j],p=a[j];
   w[j]=w[p]+w[q];
   if(rise[j]){
    int gap=p==q?(q==j-1?1:0):R[q]-R[p]-D.d[q][p+1];
    if(gap>=w[q])return false;
    w[j]-=gap+1;
   }
   if(w[j]<=0)return false;
  }
  return w[N]>=target;
 }
 int min_gap(int i,int source,const Bounds& D) {
  return max(0,R[i-1]-R[source]-D.d[i][source+1]);
 }
 int max_gap(int i,const Bounds& D) const {
  if(D.d[a[i]][i]==INF)return INF;
  return R[i-1]-R[a[i]]+D.d[a[i]][i];
 }
 Z downshift(Z c,int n) const {return n>=127?0:c>>n;}
 pair<Z,Z> range(int i,const Bounds& D) {
   Z upper=0,lower=0;
   for(auto [m,c]:x[i].term){
     int l=0,h=0;
     for(unsigned e=m;e;e&=e-1){
       int j=__builtin_ctz(e);
       l+=max(mul[j],min_gap(j,a[j],D));h+=max_gap(j,D);
     }
     upper+=ceil_shift(c,l);lower+=downshift(c,h);
   }
   return {max(x[i].low,lower),min(x[i].high,upper)};
 }
 int leading_cap(int i,int p,int q,int gx,int gy,bool tail,const Bounds& D,int original) {
   int w0=x[p].weight+x[q].weight;
   int result=original;
   auto [a0,a1]=range(p,D);auto [b0,b1]=range(q,D);
   auto [c0,c1]=range(i-1,D);
   for(int K:{4,6,9,12,15,18}){
     int power=100-K;int hi_gap=tail?max_gap(i,D):gx;
     int ax=int(downshift(a0,power+hi_gap));
     int bx=int(downshift(a1,power+gx));
     int ay=int(downshift(b0,power+gy));
     int by=int(downshift(b1,power+gy));
     if(bx<ax||by<ay)return 0;
     if((1LL+bx-ax)*(1LL+by-ay)>96)continue;
     int lo=1<<(K+rise[i]),hi=2*lo-1;
     if(!rise[i])lo=max(lo,int(downshift(c0,power)));
     int best=-1;
     for(int a=ax;a<=bx;a++)for(int b=ay;b<=by;b++){
       int loss=__builtin_popcount(unsigned(a))+__builtin_popcount(unsigned(b));
       for(int c=0;c<=1;c++){
         int sum=a+b+c;
         if(sum<lo||sum>hi)continue;
         best=max(best,w0-loss-2*c+__builtin_popcount(unsigned(sum)));
       }
     }
     if(best<0)return 0;
     result=min(result,best);
   }
   return result;
 }
 bool greater(const map<unsigned,Z>& a0,const map<unsigned,Z>& b0,const Bounds& D) {
   using S=__int128_t;
   map<unsigned,S> coeff;
   for(auto [m,c]:a0)coeff[m]+=S(c);
   for(auto [m,c]:b0)coeff[m]-=S(c);
   S upper=0;
   for(auto [m,c]:coeff) {
    if(!c)continue;
    int space=0;
    for(unsigned e=m;e;e&=e-1){
     int k=__builtin_ctz(e);
     space += c>0?max(mul[k],min_gap(k,a[k],D)):max_gap(k,D);
    }
    upper += c>0?S(ceil_shift(Z(c),space)):-S(downshift(Z(-c),space));
   }
   return upper>0;
 }
 bool gap(Bounds& D,int i,int p,int g,bool tail){
  const int c=R[i-1]-R[p];
  // g <= R_(i-1)-R_p + L_i-L_p; implements the exact value or a tail minimum.
  if(!D.add(i,p,c-g))return false;
  // g >= R_(i-1)-R_p + L_i-L_(p+1), for an exact gap.
  if(!tail && !D.add(p+1,i,g-c))return false;
  return true;
 }
 bool replay_tails(const Bounds& start) {
   constexpr int FLOOR=100;
   constexpr int FINAL=18;
   constexpr int SCALE=500;
   using Big=mpz_class;
   const Big unit=Big(1)<<SCALE;
   int state[12]{}; // 0 = not assigned, -1 = residual tail, positive = exact
   unsigned present=0;
   map<unsigned,Big> original[12];
   for(int i=0;i<=N;i++)for(auto [m,c]:x[i].term){
     present|=m;
     Big z=static_cast<unsigned long>(c>>64);z<<=64;z+=static_cast<unsigned long>(c);z<<=SCALE-FLOOR;
     original[i][m]=z;
   }
   if(!present)return true;
   auto floor2=[](const Big& z,int n){Big res;if(n<=2000)mpz_fdiv_q_2exp(res.get_mpz_t(),z.get_mpz_t(),n);return res;};
   auto ceil2=[](const Big& z,int n){Big res;mpz_cdiv_q_2exp(res.get_mpz_t(),z.get_mpz_t(),min(n,2000));return res;};
   auto check=[&](const Bounds& D, int lower[]) {
      Big prev=unit;
      for(int i=0;i<=N;i++){
        map<unsigned,Big> m;
        for(auto &[key,z]:original[i]){
          int e=0;unsigned removed=0;
          for(unsigned u=key;u;u&=u-1){
            int j=__builtin_ctz(u);
            int hi=max_gap(j,D);
            int fixed=state[j]>0?state[j]:(hi==lower[j]&&hi<=32?hi:0);
            if(fixed){e+=fixed;removed|=1u<<j;}
          }
          if(!mpz_divisible_2exp_p(z.get_mpz_t(),e))throw logic_error("inexact folded coefficient");
          m[key^removed]+=floor2(z,e);
        }
        Big L=0,H=0;int W=0;
        for(auto &[key,z]:m){
          int lo=0,hi=0;
          for(unsigned u=key;u;u&=u-1){
            int j=__builtin_ctz(u);
            lo+=lower[j];hi+=max_gap(j,D);
          }
          L+=floor2(z,hi);H+=ceil2(z,lo);
          W+=mpz_popcount(z.get_mpz_t());
        }
        if(H<unit||L>=2*unit||(!rise[i]&&i&&H<=prev))return false;
        prev=max(unit,L);
        if(i==N&&W<target)return false;
      }
      return true;
   };
   auto split=[&](auto &fn,const Bounds& D)->bool{
     if(++visits>budget){timed=true;return true;}
     int lower[12]{},selected=-1;
     for(unsigned u=present;u;u&=u-1){
        int j=__builtin_ctz(u);
        lower[j]=state[j]>0?state[j]:max({mul[j],min_gap(j,a[j],D),state[j]<0?FINAL:0});
        int top=max_gap(j,D);
        if(lower[j]>top)return false;
        if(!state[j]&&lower[j]<FINAL&&(selected<0||lower[j]<lower[selected]))selected=j;
     }
     if(!check(D,lower))return false;
     if(selected<0)return true;
     int j=selected,hi=min(FINAL,max_gap(j,D));
     for(int g=lower[j];g<=hi;g++){
       Bounds next=D;
       bool far=g==FINAL;
       if(!gap(next,j,a[j],g,far))continue;
       state[j]=far?-1:g;
       if(fn(fn,next))return true;
     }
     state[j]=0;return false;
   };
   return split(split,start);
 }
 bool inc(int i,const Bounds& initial) {
  if(!fresh(i,initial))return false;
  if(i>N)return replay_tails(initial);
  if(++visits>budget){timed=true;return true;}
  int p=a[i],q=b[i],r=rise[i];
  const int min_new=q==i-1?0:min_gap(i,q,initial);
  const int max_new=q==i-1||r?0:1;
  for(int gn=min_new;gn<=max_new;gn++){
   Bounds prefix=initial;
   if(!gap(prefix,i,q,gn,false))continue;
   if(q!=i-1&&gn==0&&x[q].low>=x[i-1].high)continue;
   int mn=max(gn,min_gap(i,p,prefix));
   if(p==q&&q==i-1)mn=max(mn,1);
   for(int go=mn;go<=max(mn,cut);go++){
    bool tail=go>=cut;int relative=go-gn;
    bool carry=r||gn;
    if(carry&&relative>=x[q].weight)break;
    if(!tail&&go==gn&&p<q&&x[p].low>=x[q].high)continue;
    Z news=ceil_shift(x[q].high,gn+r)+ceil_shift(x[p].high,go+r);
    if(news<U||(!r&&news<=x[i-1].low))break;
    Bounds D=prefix;
    if(!gap(D,i,p,go,tail))continue;
    // A later operand can require additional doublings that raise a prior
    // tail minimum. Check earlier normalized values again on that branch.
    bool prior_ok=true;
    for(int q0=1;q0<i&&prior_ok;q0++){
     Z upper=0;bool changed=false;
     for(auto [m,c]:x[q0].term){
      int shift=0;
      for(unsigned e=m;e;e&=e-1){
       int j=__builtin_ctz(e), z=max(mul[j],min_gap(j,a[j],D));
       changed |= z>mul[j]; shift+=z;
      }
      upper+=ceil_shift(c,shift);
     }
     if(changed&&(upper<U||(!rise[q0]&&upper<=x[q0-1].low)))prior_ok=false;
    }
    if(!prior_ok)continue;
    mul[i]=go;
    if(q!=i-1&&gn==0&&!greater(x[i-1].term,x[q].term,D))continue;
    if(!tail&&go==gn&&p<q&&!greater(x[q].term,x[p].term,D))continue;
    Node& z=x[i];z.term.clear();
    auto add=[&](const Node& v,int shift,unsigned flag){for(auto [m,c]:v.term){
      if(((c>>shift)<<shift)!=c)throw logic_error("inexact coefficient");
      z.term[m|flag]+=c>>shift;
    }};
    add(x[q],gn+r,0);
    add(x[p],r+(tail?0:go),tail?(1u<<i):0);
    if(!r&&q!=i-1&&!greater(z.term,x[i-1].term,D))continue;
    z.weight=0;z.high=0;z.low=0;
    for(auto [m,c]:z.term){
      z.weight+=pc(c);
      int lo_shift=0;
      for(unsigned e=m;e;e&=e-1)lo_shift+=max_gap(__builtin_ctz(e),D);
      z.low+=downshift(c,lo_shift);
      int shift=0;
      for(unsigned e=m;e;e&=e-1){
       int j=__builtin_ctz(e);
       shift+=max(mul[j],min_gap(j,a[j],D));
      }
      z.high+=ceil_shift(c,shift);
    }
    const int cap=p==q&&go==gn&&!tail?x[q].weight:x[q].weight+x[p].weight-(carry?relative+1:0);
    z.weight=min(z.weight,cap);
    z.weight=leading_cap(i,p,q,go,gn,tail,D,z.weight);
    if(z.weight<=0||z.low>=2*U||z.high<U)continue;
    if(z.weight<=101)z.high=min(z.high,2*U-(U>>(z.weight-1)));
    z.low=max(z.low,U);
    if(z.high<z.low||(!r&&z.high<=x[i-1].low))continue;
    if(inc(i+1,D))return true;
   }
  }
  return false;
 }
};
int main(int argc,char** argv){
 int id, first;
 while(cin>>id>>first){
   Job j;
   if(argc>1)j.cut=stoi(argv[1]);
   if(argc>2)j.budget=stol(argv[2]);
   if(argc>3)j.target=stoi(argv[3]);
   if(j.cut<2||j.cut>9||first<1||first>=N)throw invalid_argument("bounds");
   j.rise[first]=j.rise[N]=1;
   Bounds D;bool legal=true;
   for(int i=1;i<=N;i++){
      cin>>j.a[i]>>j.b[i];if(j.a[i]>j.b[i])swap(j.a[i],j.b[i]);
      if(j.a[i]<0||j.b[i]>=i)throw invalid_argument("DAG");
      j.R[i]=j.R[i-1]+j.rise[i];
      legal &= D.add(i,i-1,0); // L is nondecreasing
      if(j.b[i]!=i-1)legal &= D.add(i-1,i,0); // a non-latest addition immediately follows a reduced one
   }
   for(int i=1,z;i<=N;i++)cin>>z; // no prefix bounds from earlier stages
   j.x[0].term[0]=U;j.x[0].low=j.x[0].high=U;j.x[0].weight=1;
   int out=!legal||!j.inc(1,D);
   cout<<id<<' '<<out<<' '<<j.visits<<' '<<j.timed<<endl;
 }
}
