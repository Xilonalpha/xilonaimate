"""Generate a searcher with the complementary binary-phase ratio guard."""
import runpy,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
output=Path(sys.argv[1])
runpy.run_path(str(ROOT/'xilon_active_phase'/'phase_search.py'),run_name='__main__')
src=output.read_text()
def replace(a,b):
    global src
    if src.count(a)!=1:raise ValueError(f'wrong generator anchor: {a}')
    src=src.replace(a,b)
replace(' std::vector<std::vector<std::pair<int,int>>> chronological,core_chron;',
        ' std::vector<std::vector<std::pair<int,int>>> chronological,core_chron,phase_pair;')
replace('  coefficients.resize(1<<n);sums.resize(1<<n);small.resize(1<<n);',
'''  phase_pair.assign(4,{});
  if(joint_search){
    I dom(n+1);dom[0]=1;
    for(int i=0;i<n;++i)dom[i+1]=(1<<(i+1))|(dom[a[i]]&dom[b[i]]);
    for(int t=0;t<4;++t){
      const int u=t<2?j:n, H=t<2?2:4, v=t%2==0?j-1:n-1, K=t%2==0?2:4;
      int r=31-__builtin_clz(unsigned(dom[u]&dom[v])), f=std::min(H,K);
      std::vector<I> Q(n+1);Q[r]={0};
      std::function<const I&(int)> at=[&](int w)->const I& {
        if(!Q[w].empty())return Q[w];
        if(w<r)throw std::runtime_error("bad pair dominator");
        Q[w]=at(a[w-1]);
        for(int q:at(b[w-1]))Q[w].push_back(q|(1<<(w-1)));
        return Q[w];
      };
      std::map<int,int> C;
      for(int m:at(u))C[m]+=K/f;
      for(int m:at(v))C[m]-=H/f;
      for(auto [m,c]:C)if(c)phase_pair[t].emplace_back(m,c);
    }
  }
  coefficients.resize(1<<n);sums.resize(1<<n);small.resize(1<<n);''')
replace('   auto [dL,vL]=evaluate(lo,n);',
'''   if(joint_search)for(int t:{1,2,0,3}){
     I powers,coeff;int scale=0;
     for(auto [m,c]:phase_pair[t]){
       const I& point=c>0?lo:hi;
       int s=0;bool finite=true;
       for(int x=m;x;x&=x-1){int z=point[bit(x)];if(z<0){finite=false;break;}s+=z;}
       if(finite){scale=std::max(scale,s);powers.push_back(s);coeff.push_back(c);}
     }
     if(scale<=1200){
       Z upper=0;
       for(size_t x=0;x<powers.size();++x)upper+=Z(coeff[x])<<(scale-powers[x]);
       if(upper<=0)return finish("[\\\"phase-pair\\\","+std::to_string(t)+",0]");
     }
   }
   auto [dL,vL]=evaluate(lo,n);''')
output.write_text(src)
