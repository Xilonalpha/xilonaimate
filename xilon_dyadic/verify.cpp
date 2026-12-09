#include <algorithm>
#include <array>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
struct Cell {int lead, weight;};
int main(int argc,char**argv){
 const int k=stoi(argv[1]), S=1<<k, half=S/2;
 vector<int> ones(S);
 for(int j=0;j<S;j++) ones[j]=__builtin_popcount(j);
 int id, first;
 while(cin>>id>>first){
  array<int,12> a{}, b{}, rise{}, height{}, required{}, limit{};
  for(int j=1;j<=11;j++){
   cin>>a[j]>>b[j]; if(a[j]>b[j])swap(a[j],b[j]);
   rise[j]=(j==first||j==11); height[j]=height[j-1]+rise[j];
   required[j-1]=(a[j]==j-1&&b[j]==j-1);
  }
  for(int j=1;j<=11;j++)cin>>limit[j];
  auto gap=[&](int source,int dest){
   int g=height[dest]-height[source];
   for(int v=source+1;v<dest;v++)g+=required[v];
   return g;
  };
  array<vector<Cell>,12> possible;
  possible[0].push_back({half,1});
  for(int j=1;j<=11&&!possible[j-1].empty();j++){
   vector<int> bound(S,-1);
   const auto low=a[j], high=b[j];
   for(const auto &[z,wz]:possible[high]){
    for(const auto &[x,wx]:possible[low]){
     if(low==high&&x!=z)continue;
     for(int d=0;d<=1;d++){
      if(d<gap(high,j)||(high==j-1&&d!=rise[j]))continue;
      int minimum=max(d,gap(low,j));
      if(low==high&&high==j-1)minimum=max(minimum,d+1);
      for(int e=min(k,minimum);e<=k;e++){
       if(e==d&&x>z)continue;
       int A=x>>e, B=z>>d;
       // Remainders in units of 1/S. hi2 is twice the upper
       // endpoint, minus one when that endpoint is open.
       auto rem=[&](int X,int W,int delta,bool aggregate){
        int unit=S>>delta, lo=(X% (1<<delta))*unit;
        int hi2=2*lo+(W>ones[X] ? 2*unit-1 : 0);
        return array<int,2>{aggregate?0:lo,hi2};
       };
       auto L=rem(x,wx,e,e==k), R=rem(z,wz,d,false);
       // Calculate sum endpoint inclusivity separately from lengths.
       int lai=L[1]%2, rai=R[1]%2;
       int hi=(L[1]+lai+R[1]+rai)/2;
       for(int n=A+B;n<=A+B+1;n++){
        const int c=n-A-B;
        if(!c&&L[0]+R[0]>=S)continue;
        if(c&&(hi<S||(hi==S&&(lai||rai))))continue;
        if(n<half||n>=S||(!rise[j]&&n<possible[j-1].front().lead))continue;
        int loss=ones[A]+ones[B]+2*c-ones[n];
        if(d>0)loss=max(loss,max(e,minimum)-d+1);
        int weight=(low==high&&e==d)?wx:wx+wz-loss;
        weight=min(weight,limit[j]);
        if(weight>=ones[n])bound[n]=max(bound[n],weight);
       }
      }
     }
    }
   }
   for(int n=half;n<S;n++)if(bound[n]>=0)possible[j].push_back({n,bound[n]});
  }
  int top=-1;
  for(const auto &c:possible[11])top=max(top,c.weight);
  cout<<id<<' '<<top<<'\n';
 }
}
