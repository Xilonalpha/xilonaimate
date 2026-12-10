// Independent finite check of the conditional three-relation table.
// No source from any historical executable is loaded.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
#include <numeric>
#include <map>
#include <utility>
struct Relation { int positive,negative; std::vector<std::pair<int,int>> identities; };
struct Equalities {
 std::array<unsigned char,256> p;
 int size=256;
 Equalities(){for(int i=0;i<256;i++)p[i]=i;}
 int find(int x){while(p[x]!=x){p[x]=p[p[x]];x=p[x];}return x;}
 void insert(const Relation& r){
  for(auto [i,j]:r.identities){int a=find(i),b=find(j);if(a!=b){p[a]=b;--size;}}
 }
};
int main(){
 std::vector<Relation> R;
 for(int u=1;u<256;++u) if(__builtin_popcount(u)==2||__builtin_popcount(u)==3){
  int pivot=u & -u;
  // Canonical orientation: lowest supported coordinate lies on the positive side.
  for(int s=(u-1)&u;s;s=(s-1)&u) if(s&pivot){
   int t=u^s,free=255^u;
   Relation r{s,t,{}};
   for(int z=free;;z=(z-1)&free){r.identities.emplace_back(s|z,t|z);if(z==0)break;}
   R.push_back(r);
  }
 }
 auto det=[](auto a,auto b){return a.first*b.second-a.second*b.first;};
 auto dot=[](auto a,auto b){return a.first*b.first+a.second*b.second;};
 auto positive_kernel=[&](const Relation& a,const Relation& b){
  std::vector<std::pair<int,int>> columns;
  for(int j=0;j<8;++j){int k=1<<j;columns.emplace_back(((a.positive&k)!=0)-((a.negative&k)!=0),
                                                      ((b.positive&k)!=0)-((b.negative&k)!=0));}
  for(auto t:columns){
   if(t.first==0&&t.second==0)continue;
   t={-t.first,-t.second};bool member=false;
   for(auto u:columns)if(det(u,t)==0&&dot(u,t)>0){member=true;break;}
   // Every two-dimensional cone point is a nonnegative combination
   // of at most two generators (or lies on a single ray).
   for(auto u:columns)for(auto v:columns){
    int d=det(u,v);
    if(d>0&&det(u,t)>=0&&det(t,v)>=0)member=true;
   }
   if(!member)return false;
  }
  return true;
 };
 std::map<int,long long> hist;
 long long pairs=0,extensions=0,bounded=0;
 for(unsigned i=0;i<R.size();i++)for(unsigned j=i+1;j<R.size();j++){
  Equalities q;
  q.insert(R[i]);q.insert(R[j]);
  if(3*q.size<=512||!positive_kernel(R[i],R[j]))continue;
  ++pairs;
  for(unsigned k=0;k<R.size();k++)if(k!=i&&k!=j){
   auto p=q;p.insert(R[k]);
   ++extensions;++hist[p.size*3];bounded+=p.size*3<=512;
  }
 }
 std::cout<<"{\"relations\":"<<R.size()<<",\"pairs\":"<<pairs<<",\"extensions\":"<<extensions
          <<",\"bounded\":"<<bounded<<",\"unbounded\":"<<extensions-bounded<<",\"new_exclusions\":0,\"histogram\":{";
 bool first=true;
 for(auto [k,v]:hist){if(!first)std::cout<<",";first=false;std::cout<<'"'<<k<<"\":"<<v;}
 std::cout<<"}}\n";
}
