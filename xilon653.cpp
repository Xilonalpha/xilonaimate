#include <iostream>
#include <vector>
#include <array>
#include <numeric>
#include <map>
using namespace std;
struct R{int a,b;vector<pair<int,int>> e;};
int root(array<int,256>&p,int x){while(p[x]!=x)x=p[x];return x;}
int add(array<int,256>&p,const R&r,int k){for(auto [x,y]:r.e){x=root(p,x);y=root(p,y);if(x!=y){p[x]=y;--k;}}return k;}
int main(){vector<R> rs;for(int a=1;a<256;a++)for(int b=1;b<256;b++)if(!(a&b)&&__builtin_popcount(a|b)<=3&&__builtin_ctz(a)<__builtin_ctz(b)){R r{a,b,{}};for(int x=0;x<256;x++)if(!(x&(a|b)))r.e.push_back({x|a,x|b});rs.push_back(r);}long long pairs=0,total=0,pass=0;map<int,long long> hist;for(int i=0;i<rs.size();i++)for(int j=i+1;j<rs.size();j++){array<int,256> p;iota(p.begin(),p.end(),0);int k=add(p,rs[i],256);k=add(p,rs[j],k);if(3*k<=512)continue; // exact positivity test for pair via column cone
vector<pair<int,int>> vs;for(int z=0;z<8;z++){int m=1<<z;vs.push_back({!!(rs[i].a&m)-!!(rs[i].b&m),!!(rs[j].a&m)-!!(rs[j].b&m)});}auto det=[](auto a,auto b){return a.first*b.second-a.second*b.first;};bool ok=true;for(auto [x,y]:vs){pair<int,int> t{-x,-y};bool yes=!x&&!y;for(auto a:vs){if(!det(t,a)&&t.first*a.first+t.second*a.second>0)yes=true;for(auto b:vs){int d=det(a,b);if(d&&det(t,b)*d>=0&&det(a,t)*d>=0)yes=true;}}if(!yes)ok=false;}if(!ok)continue;++pairs;for(int l=0;l<rs.size();l++)if(l!=i&&l!=j){auto q=p;int h=3*add(q,rs[l],k);++total;++hist[h];if(h<=512)++pass;}}cout<<"{\"relations\":"<<rs.size()<<",\"pairs\":"<<pairs<<",\"extensions\":"<<total<<",\"bounded\":"<<pass<<",\"unbounded\":"<<total-pass<<",\"new_exclusions\":0,\"histogram\":{";bool first=true;for(auto [k,v]:hist){if(!first)cout<<",";first=false;cout<<'"'<<k<<"\":"<<v;}cout<<"}}\n";}
