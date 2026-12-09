#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <numeric>
#include <sstream>
#include <stdexcept>
#include <string>
#include <tuple>
#include <vector>
#include <gmpxx.h>

using U=mpz_class;
constexpr int N=11,S=1<<N;
using I=std::array<int,N>;
using X=std::array<U,N+1>;
int bw(const U& x) {return x?int(mpz_sizeinbase(x.get_mpz_t(),2)):0;}
int pc(const U& x) {return int(mpz_popcount(x.get_mpz_t()));}
int lowbit(int m){return __builtin_ctz(unsigned(m));}
U sh(const U& x,int s){if(s<0||s>1100)throw std::runtime_error("integer_resource_shift");return x<<s;}
U plus(const U& x,const U& y){return x+y;}
int floor_ratio(U a,U b) {
    if(!a||!b)throw std::runtime_error("ratio");
    int q=bw(a)-bw(b);
    if(q>=0 ? a<sh(b,q) : sh(a,-q)<b) --q;
    return q;
}
std::string nums(const std::vector<int>& v) {
    std::string s="[";for(size_t i=0;i<v.size();++i){if(i)s+=",";s+=std::to_string(v[i]);}return s+"]";
}
std::string quote(const std::string& str){
    std::string s="\"";for(char x:str){if(x=='"'||x=='\\')s+='\\';s+=x;}return s+"\"";
}
struct Search{
    std::string id; int j,budget,seen=0;
    I p{},initial{};
    std::vector<std::vector<int>> groups,dep;
    std::vector<int> packets;
    std::array<std::vector<int>,N+1> terms;
    std::vector<std::tuple<int,int,int>> phases;
    std::map<std::string,int> stat;
    std::vector<U> c=std::vector<U>(S),c2=std::vector<U>(S);
    std::array<int,S> sums{},fulls{};
    bool read(){
        if(!(std::cin>>id>>j))return false;
        for(int& x:p)std::cin>>x;
        for(int& x:initial)std::cin>>x;
        groups.clear();packets.clear();dep.assign(N,{});
        int c;std::cin>>c;
        for(int g=0;g<c;++g){int len;std::cin>>len;std::vector<int> v(len);for(int& x:v)std::cin>>x;groups.push_back(v);}
        std::cin>>c;packets.resize(c);for(int& x:packets)std::cin>>x;
        for(int i=0;i<N;++i)for(int k=p[i]+1;k<i;++k)if(p[k]==k)dep[i].push_back(k);
        terms[0]={0};for(int i=0;i<N;++i){terms[i+1]=terms[i];for(int m:terms[p[i]])terms[i+1].push_back(m|(1<<i));}
        phases={{j-1,2,0},{j,2,1},{10,4,0},{11,4,1}};
        return true;
    }
    std::pair<X,U> values(const I& b,int n){
        int exp=0;for(int x:b)if(x>=0) exp+=x;
        if(exp>980)throw std::runtime_error("integer_resource");
        X a{};U denom=U(1)<<exp;a[0]=denom;
        for(int i=0;i<n;++i)a[i+1]=a[i]+(b[i]<0?U(0):U(a[p[i]]>>b[i]));
        return {a,denom};
    }
    std::tuple<U,U,U> affine(const X& orig,U denom,const I& b,int n,int i){
        X a{};a[i+1]=orig[p[i]];
        for(int k=i+1;k<n;++k)a[k+1]=a[k]+(b[k]<0?U(0):U(a[p[k]]>>b[k]));
        return {orig[n]-(b[i]<0?U(0):U(a[n]>>b[i])),a[n],denom};
    }
    int pure_cap(const I& lo,const I& hi){
        int out=0;
        for(int m:packets){
            U prod=1,exact=1;int denominator=0,used=0;
            for(int t=m;t;t&=t-1){int i=lowbit(t);if(hi[i]<0)continue;
                int e=hi[i];denominator+=e;
                if(denominator>980)throw std::runtime_error("integer_resource");
                U a=(U(1)<<e)+1;prod*=a;
                if(lo[i]==e){exact*=a;++used;}
            }
            int size=__builtin_popcount(unsigned(m)),cap=pc(exact)<<(size-used);
            int level=bw(prod)-1-denominator;
            if(level>0&&size-level>=0&&size-level<=9)cap=std::min(cap,1<<(size-level));
            out+=cap;
        }return out;
    }
    std::string leaf(std::string s,std::string encoded=""){++stat[s];return encoded.empty()?quote(s):encoded;}
    std::string visit(I lo,I hi){
        if(++seen>budget)throw std::runtime_error("node_budget");
        std::string log="[",body;
        auto update=[&](int i,int k,bool upper,const std::string& label){
            int& x=upper?hi[i]:lo[i];
            if(upper?(x!=-1&&k>=x):k<=x)return false;
            if(log.size()>1)log+=',';
            log+="["+label+","+std::to_string(i)+","+std::to_string(k)+"]";
            // -1 is the infinity marker; represent an impossible negative cap
            // with a distinct sentinel and stop before numerical evaluation.
            x=upper&&k<0?-2:k;
            return true;
        };
        auto set=[&](int i,int k,bool upper,const std::string& name){
            return update(i,k,upper,quote(name));
        };
        while(true){
            bool empty=false;for(int i=0;i<N;++i)if(hi[i]!=-1&&hi[i]<lo[i])empty=true;
            if(empty){body=leaf("empty");break;}
            auto [A,ad]=values(lo,N);
            auto [B,bd]=values(hi,N-1);
            for(auto [k,b,w]:phases){
                if(w?A[k]<U(b)*ad:B[k]>=U(b)*bd){
                    body=leaf("phase","[\"phase\","+std::to_string(k)+","+std::to_string(b)+","+std::to_string(w)+"]");break;
                }
            }
            if(!body.empty())break;
            bool changed=false;
            for(int i=0;i<N;++i)if(!dep[i].empty()){
                int b=0;for(int t:dep[i])b+=lo[t];
                changed|=set(i,b,false,"dio-lo");
                if(hi[i]>=0)for(int t:dep[i])changed|=set(t,hi[i]-b+lo[t],true,"dio-hi");
            }
            for(const auto& g:groups)for(size_t h=1;h<g.size();++h){
                int a=g[h-1],b=g[h];
                changed|=set(b,lo[a],false,"sort-lo");
                if(hi[b]>=0)changed|=set(a,hi[b],true,"sort-hi");
            }
            if(changed)continue;
            int w[N+1]={1};
            for(int i=0;i<N-1;++i){
                int z=w[i]+w[p[i]];
                if(i+1==j)z=std::min(z-lo[i]-1,1<<(j-1));
                else if(hi[i]==lo[i]&&lo[i]+(i>=j)-(p[i]>=j)==0)--z;
                w[i+1]=z;
            }
            if(*std::min_element(w,w+N)<=0){body=leaf("prefix-empty");break;}
            if(set(N-1,w[N-1]+w[p[N-1]]-514-(p[N-1]<j),true,"last-carry-hi"))continue;
            bool restarted=false;
            for(auto [k,b,want]:phases){
                for(int i=0;i<k;++i)if(hi[i]!=lo[i]){
                    auto [a,c,d]=want?affine(A,ad,lo,k,i):affine(B,bd,hi,k,i);
                    if(a>=U(b)*d)continue;
                    int z=floor_ratio(c,U(b)*d-a);
                    auto desc="[\"phase-cut\","+std::to_string(k)+","+std::to_string(b)+","+std::to_string(want)+"]";
                    if(update(i,z+(want?0:1),want,desc)){restarted=true;break;}
                }
                if(restarted)break;
            }
            if(restarted)continue;
            if(pure_cap(lo,hi)<=512){body=leaf("packet");break;}
            int f=0;int shift[N];int scale=0,normal=std::accumulate(lo.begin(),lo.end(),0);
            for(int i=0;i<N;++i){shift[i]=0;if(hi[i]==lo[i]){f|=1<<i;shift[i]=lo[i];scale+=lo[i];}}
            if(normal>980)throw std::runtime_error("integer_resource");
            auto& sum=sums;auto& full=fulls;sum[0]=full[0]=0;
            for(int m=1;m<S;++m){int t=lowbit(m);sum[m]=sum[m&(m-1)]+shift[t];full[m]=full[m&(m-1)]+lo[t];}
            auto coeff=[&](int k,std::vector<U>& dst){
                std::fill(dst.begin(),dst.end(),U(0));for(int m:terms[k])dst[m&~f]+=U(1)<<(scale-sum[m]);
                int total=0;for(const U& u:dst)total+=pc(u);return total;
            };
            int raw=coeff(N,c),need=raw-512;
            if(need<=0){body=leaf("weight");break;}
            int bins[1024]={};
            for(int m=0;m<S;++m)if(c[m]){
                int e=normal-scale-full[m];U u=c[m];
                while(u){U top=U(1)<<mpz_scan1(u.get_mpz_t(),0);u-=top;++bins[e+bw(top)-1];}
            }
            U mass=0,target=U(4)<<normal;
            for(int k=1023,kleft=need;k>=0&&kleft>0&&mass<target;--k){
                int z=std::min(kleft,bins[k]);if(z)mass=plus(mass,sh(U(z),k));kleft-=z;
            }
            if(mass<target){body=leaf("transport");break;}
            w[0]=1;bool bad=false;
            for(int i=0;i<N;++i){
                int gap=lo[i]+(i>=j)-(p[i]>=j),cap=w[i]+w[p[i]];
                if(i+1==j||i+1==N)cap-=gap+1;
                else if(lo[i]==hi[i]&&gap==0)--cap;
                if(i+1==j)cap=std::min(cap,1<<(j-1));
                if(i+1<N&&cap>0)cap=std::min(cap,coeff(i+1,c2));
                w[i+1]=cap;
                if(cap<=0){bad=true;break;}
            }
            if(bad||w[N]<=512){body=leaf("first-rise-carry");break;}
            int idx=-1;std::tuple<int,int,int,int> best{};
            for(int i=0;i<N;++i)if(hi[i]!=lo[i]){
                int lost=0,bit=1<<i;
                for(int m=0;m<S;++m)if((m&bit)&&c[m]&&c[m^bit]){
                    U a=c[m^bit],b=c[m];
                    lost+=pc(a)+pc(b)-pc(plus(sh(a,lo[i]),b));
                }
                auto test=std::tuple(-lost,hi[i]<0?1000:hi[i]-lo[i],lo[i],i);
                if(idx<0||test<best){idx=i;best=test;}
            }
            if(idx<0)throw std::runtime_error("candidate_not_excluded");
            I dl=lo,dh=hi;dl[idx]++;dh[idx]=lo[idx];++stat["split"];
            std::string left=visit(lo,dh),right=visit(dl,hi);
            body="[\"split\","+std::to_string(idx)+","+std::to_string(lo[idx])+","+left+","+right+"]";
            break;
        }
        return "["+log+"],"+body+"]";
    }
    void run(){
        seen=0;stat.clear();
        try{
            I hi{};hi.fill(-1);
            auto root=visit(initial,hi);
            std::ostringstream s;
            s<<"{\"id\":"<<quote(id)<<",\"status\":\"closed\",\"parents\":"<<nums({p.begin(),p.end()})<<",\"rise\":"<<j
             <<",\"groups\":[";
            for(size_t i=0;i<groups.size();++i){if(i)s<<",";s<<nums(groups[i]);}
            s<<"],\"nodes\":"<<seen<<",\"types\":{";
            bool sep=false;for(auto [k,v]:stat){if(sep)s<<",";s<<quote(k)<<":"<<v;sep=true;}
            s<<"},\"proof\":"<<root<<"}";
            std::cout<<s.str()<<std::endl;
        }catch(const std::runtime_error& e){
            std::cout<<"{\"id\":"<<quote(id)<<",\"status\":"<<quote(e.what())<<",\"nodes\":"<<seen<<"}"<<std::endl;
        }
    }
};
int main(int argc,char** argv){
    Search s;s.budget=argc>1?std::stoi(argv[1]):300;
    while(s.read())s.run();
}
