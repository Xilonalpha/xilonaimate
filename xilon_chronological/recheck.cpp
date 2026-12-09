#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <vector>
#include <stdexcept>
using namespace std;
using Z=__uint128_t;
constexpr int M=11;
constexpr Z unit=Z(1)<<80;
struct Mon {unsigned mask; Z coeff;};
struct Node {vector<Mon> v; int h=0; Z lower=0,upper=0;};
struct Search {
  array<Node,12> chain;
  int p[12]{},t[12]{},b[12]{},choice[12]{};
  long count=0,limit=110000;
  int k=7,target=513;
  bool timed=false;
  bool enough(int end){
    int h[12]{};
    for(int j=0;j<=end;j++)h[j]=chain[j].h;
    for(int j=end+1;j<=M;j++){
      int dist=0;
      if(p[j]==j-1)dist=1;
      else{
        for(int x=p[j]+1;x<j;x++){
          dist+=b[x];
          if(x>p[j]+1&&p[x]==x-1)dist+=x<=end?choice[x]:1;
        }
      }
      if(b[j]&&dist>=h[j-1])return false;
      h[j]=h[j-1]+h[p[j]]-(b[j]?dist+1:0);
    }
    return h[M]>=target;
  }
  static int pop(Z z){return __builtin_popcountll(uint64_t(z>>64))+__builtin_popcountll(uint64_t(z));}
  static Z ceil2(Z z, unsigned d){
    if(d==0)return z;
    if(d>=127)return z!=0;
    return (z+((Z(1)<<d)-1))>>d;
  }
  bool nc(int j){
    if(!enough(j-1))return false;
    if(j==M+1)return true;
    if(++count>limit){timed=true;return true;}
    const int a=p[j],n=j-1, r=b[j];
    int minimum=a==n?1:0;
    if(a!=n)for(int u=a+1;u<=n;u++){
      minimum+=b[u];
      if(u>a+1 && p[u]==u-1)minimum+=choice[u];
    }
    auto &next=chain[j];
    auto &Left=chain[n];auto &Right=chain[a];
    for(int s=max(minimum,k);s>=minimum;s--){
      if(r&&s>=Left.h)continue;
      if(s==0&&a<n&&Right.lower>=Left.upper)continue;
      if(r&&Left.upper+ceil2(Right.upper,s)<2*unit)continue;
      bool symbol=s>=k;
      choice[j]=s;
      unsigned flag=symbol?1u<<j:0;
      int shift=symbol?0:s;
      next.v.clear();
      size_t x=0,y=0;
      while(x<Left.v.size()||y<Right.v.size()){
        unsigned lm=x<Left.v.size()?Left.v[x].mask:~0u;
        unsigned rm=y<Right.v.size()?(Right.v[y].mask|flag):~0u;
        unsigned mask=min(lm,rm);Z v=0;
        if(lm==mask){const Z c=Left.v[x++].coeff;if((c>>r)<<r!=c)throw logic_error("inexact"); v+=c>>r;}
        if(rm==mask){const Z c=Right.v[y++].coeff;const int d=shift+r;if((c>>d)<<d!=c)throw logic_error("inexact");v+=c>>d;}
        next.v.push_back({mask,v});
      }
      Z high=0;int w=0;
      for(auto [mask,v]:next.v){
        int ssum=0;w+=pop(v);
        while(mask){int i=__builtin_ctz(mask);ssum+=choice[i];mask-=1u<<i;}
        high+=ceil2(v,ssum);
      }
      Z low=next.v[0].mask?0:next.v[0].coeff;
      next.h=min(w,Left.h+Right.h-(r?s+1:0));
      if(next.h<=0||low>=2*unit||high<unit)continue;
      next.lower=max(unit,low);
      if(next.h<=81)high=min(high,2*unit-(unit>>(next.h-1)));
      next.upper=high;
      if(high<next.lower)continue;
      if(nc(j+1))return true;
    }
    return false;
  }
};
int main(int argc,char**argv){
  int id,r;
  while(cin>>id>>r){
    Search s;
    if(argc>1)s.k=stoi(argv[1]);
    if(argc>2)s.limit=stol(argv[2]);
    if(argc>3)s.target=stoi(argv[3]);
    if(!(2<=s.k&&s.k<=8))throw invalid_argument("scale");
    s.b[r]=s.b[M]=1;
    s.chain[0]={{Mon{0,unit}},1,unit,unit};
    bool star=true;
    for(int i=1;i<=M;i++){int a,b;cin>>a>>b;star&=max(a,b)==i-1&&min(a,b)>=0;s.p[i]=min(a,b);}
    for(int i=1;i<=M;i++)cin>>s.t[i]; // Deliberately ignore external bounds.
    int result=star&&!s.nc(1);
    cout<<id<<' '<<result<<' '<<s.count<<' '<<s.timed<<endl;
  }
}
