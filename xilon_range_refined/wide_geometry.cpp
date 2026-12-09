#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <limits>
#include <map>
#include <stdexcept>
using namespace std;
using Z=__uint128_t;
constexpr int N=11, INF=100000;
constexpr Z U=Z(1)<<116;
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
 bool gap(Bounds& D,int i,int p,int g,bool tail){
  const int c=R[i-1]-R[p];
  // g <= R_(i-1)-R_p + L_i-L_p; implements the exact value or a tail minimum.
  if(!D.add(i,p,c-g))return false;
  // g >= R_(i-1)-R_p + L_i-L_(p+1), for an exact gap.
  if(!tail && !D.add(p+1,i,g-c))return false;
  return true;
 }
 bool inc(int i,const Bounds& initial) {
  if(!fresh(i,initial))return false;
  if(i>N)return true;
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
    Node& z=x[i];z.term.clear();
    auto add=[&](const Node& v,int shift,unsigned flag){for(auto [m,c]:v.term){
      if(((c>>shift)<<shift)!=c)throw logic_error("inexact coefficient");
      z.term[m|flag]+=c>>shift;
    }};
    add(x[q],gn+r,0);
    add(x[p],r+(tail?0:go),tail?(1u<<i):0);
    z.weight=0;z.high=0;z.low=0;
    for(auto [m,c]:z.term){
      z.weight+=pc(c);
      if(!m)z.low=c;
      int shift=0;
      for(unsigned e=m;e;e&=e-1){
       int j=__builtin_ctz(e);
       shift+=max(mul[j],min_gap(j,a[j],D));
      }
      z.high+=ceil_shift(c,shift);
    }
    const int cap=p==q&&go==gn&&!tail?x[q].weight:x[q].weight+x[p].weight-(carry?relative+1:0);
    z.weight=min(z.weight,cap);
    if(z.weight<=0||z.low>=2*U||z.high<U)continue;
    if(z.weight<=117)z.high=min(z.high,2*U-(U>>(z.weight-1)));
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
   if(j.cut<2||j.cut>11||first<1||first>=N)throw invalid_argument("bounds");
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
