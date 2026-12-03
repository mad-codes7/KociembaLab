#pragma once
#include "cube.hpp"
#include <unordered_map>
#include <unordered_set>
#include <deque>
#include <chrono>
#include <optional>
#include <functional>
#include <cmath>
#include <limits>
namespace kl {
struct Hash{size_t operator()(const State& s)const noexcept{size_t h=1469598103934665603ULL;for(auto x:s){h^=x;h*=1099511628211ULL;}return h;}};
inline const State goal=compact(solved);
inline int inverse(int m){return m%3==0?m+2:m%3==2?m-2:m;}
using Path=std::vector<int>;
using Clock=std::chrono::steady_clock;
struct Limits{double seconds=5;uint64_t nodes=100000;int depth=24;double memory_mb=128;bool pruning=true;bool pattern=true;bool trace=false;};
struct Stop:std::runtime_error{using std::runtime_error::runtime_error;};
struct Edge{State parent,child;int move;bool reverse;};
struct Sample{uint64_t generated,expanded;double elapsed_ms;};
struct Meter{
 Limits l;Clock::time_point start=Clock::now();uint64_t expanded=0,generated=0,peak=0;
 std::vector<Edge> edges;std::vector<Sample> samples;
 double elapsed()const{return std::chrono::duration<double,std::milli>(Clock::now()-start).count();}
 void check(uint64_t states){peak=std::max(peak,states);if(elapsed()>=l.seconds*1000)throw Stop("time_limit");if(states*512.0>l.memory_mb*1048576)throw Stop("estimated_memory_limit");}
 void generate(uint64_t states){check(states);if(generated>=l.nodes)throw Stop("node_limit");++generated;if(l.trace&&samples.size()<200&&(generated==1||generated%std::max<uint64_t>(100,l.nodes/200)==0))samples.push_back({generated,expanded,elapsed()});}
 void edge(const State&a,const State&b,int m,bool reverse=false){if(l.trace&&edges.size()<240)edges.push_back({a,b,m,reverse});}
};
struct Pattern{
 bool corner;std::array<int,3> pieces;int base,n,radix;std::vector<int8_t> distances;
 int key(const std::array<int,3>& p,const std::array<int,3>& o)const{int k=0;for(int i=0;i<3;i++)k=k*radix+p[i]*base+o[i];return k;}
 void unpack(int k,std::array<int,3>&p,std::array<int,3>&o)const{for(int i=2;i>=0;i--){int v=k%radix;k/=radix;p[i]=v/base;o[i]=v%base;}}
 Pattern(bool c,std::array<int,3> selected):corner(c),pieces(selected),base(c?3:2),n(c?8:12),radix(n*base),distances(radix*radix*radix,-1){
  int po=c?0:16,oo=c?8:28;
  std::array<std::array<int,12>,18> dest{};for(int m=0;m<18;m++)for(int j=0;j<n;j++)dest[m][transitions[m][po+j]]=j;
  int g=key(pieces,{0,0,0});distances[g]=0;std::deque<int> q{g};
  while(!q.empty()){int k=q.front();q.pop_front();std::array<int,3>p,o;unpack(k,p,o);
   for(int m=0;m<18;m++){std::array<int,3> np,no;for(int i=0;i<3;i++){np[i]=dest[m][p[i]];no[i]=(o[i]+transitions[m][oo+np[i]])%base;}int nk=key(np,no);if(distances[nk]<0){distances[nk]=distances[k]+1;q.push_back(nk);}}
  }
 }
 int value(const State&s)const{int po=corner?0:16,oo=corner?8:28;std::array<int,3>p{},o{};for(int i=0;i<3;i++){for(int j=0;j<n;j++)if(s[po+j]==pieces[i]){p[i]=j;o[i]=s[oo+j];break;}}return distances[key(p,o)];}
 size_t size()const{return std::count_if(distances.begin(),distances.end(),[](int x){return x>=0;});}
};
inline const std::array<Pattern,4>& patterns(){static const std::array<Pattern,4> p={Pattern(true,{0,1,2}),Pattern(true,{4,5,6}),Pattern(false,{0,1,2}),Pattern(false,{8,9,10})};return p;}
inline int heuristic(const State&s,bool pattern=true){int c=0,e=0;for(int i=0;i<8;i++)c+=s[i]!=i||s[8+i]!=0;for(int i=0;i<12;i++)e+=s[16+i]!=i||s[28+i]!=0;int h=std::max((c+3)/4,(e+3)/4);if(pattern)for(auto& p:patterns())h=std::max(h,p.value(s));return h;}
struct Parent{State state;int move;int depth;};
using Parents=std::unordered_map<State,Parent,Hash>;
inline Path path_to(const Parents&p,State s){Path path;while(p.at(s).move>=0){auto v=p.at(s);path.push_back(v.move);s=v.state;}std::reverse(path.begin(),path.end());return path;}
inline std::optional<Path> bfs(const State&s,Meter&m){Parents p{{s,{s,-1,0}}};std::deque<State>q{s};while(!q.empty()){m.check(p.size()+q.size());auto a=q.front();q.pop_front();if(a==goal)return path_to(p,a);int d=p.at(a).depth;if(d>=m.l.depth)continue;++m.expanded;for(int k=0;k<18;k++){m.generate(p.size()+q.size());auto b=turn(a,k);if(p.emplace(b,Parent{a,k,d+1}).second){m.edge(a,b,k);q.push_back(b);m.check(p.size()+q.size());}}}return {};}
inline std::optional<Path> bidirectional(const State&s,Meter&m){if(s==goal)return Path{};Parents a{{s,{s,-1,0}}},b{{goal,{goal,-1,0}}};std::vector<State>fa{s},fb{goal};int da=0,db=0;
 while(!fa.empty()&&!fb.empty()&&da+db<m.l.depth){bool forward=fa.size()<=fb.size();auto& own=forward?a:b;auto& other=forward?b:a;auto& front=forward?fa:fb;std::vector<State> next;std::optional<Path> best;
 for(const auto& x:front){m.check(a.size()+b.size()+fa.size()+fb.size()+next.size());++m.expanded;for(int k=0;k<18;k++){m.generate(a.size()+b.size()+fa.size()+fb.size()+next.size());auto y=turn(x,k);if(!own.emplace(y,Parent{x,k,own.at(x).depth+1}).second)continue;m.edge(x,y,k,!forward);next.push_back(y);if(other.contains(y)){auto p=path_to(a,y),r=path_to(b,y);for(auto i=r.rbegin();i!=r.rend();++i)p.push_back(inverse(*i));if(!best||p.size()<best->size())best=p;}}}if(best)return best;front=std::move(next);if(forward)++da;else ++db;
 }return {};
}
inline std::optional<Path> depth_search(const State&s,Meter&m,bool informed){Path path,answer;std::unordered_set<State,Hash>anc{s};int next_bound=0;std::function<bool(const State&,int,int,int)> visit=[&](const State&a,int g,int bound,int prev){m.check(anc.size()+path.size());int f=g+(informed?heuristic(a,m.l.pattern):0);if(f>bound){next_bound=std::min(next_bound,f);return false;}if(a==goal){answer=path;return true;}if(g==bound){next_bound=std::min(next_bound,g+1);return false;}++m.expanded;for(int k=0;k<18;k++){if(m.l.pruning&&!allowed(prev,k))continue;m.generate(anc.size()+path.size());auto b=turn(a,k);if(!anc.insert(b).second)continue;m.edge(a,b,k);path.push_back(k);if(visit(b,g+1,bound,k))return true;path.pop_back();anc.erase(b);}return false;};
 for(int bound=informed?heuristic(s,m.l.pattern):0;bound<=m.l.depth;){next_bound=std::numeric_limits<int>::max();if(visit(s,0,bound,-1))return answer;if(!informed)++bound;else if(next_bound==std::numeric_limits<int>::max())break;else bound=std::max(bound+1,next_bound);}return {};
}
struct Result{std::string status="depth_limit";std::optional<Path> path;double elapsed_ms=0;uint64_t expanded=0,generated=0,peak=0;std::vector<Edge> edges;std::vector<Sample> samples;};
inline Result solve(const std::string& state,const std::string& algorithm,Limits l){if(!(l.seconds>0&&l.seconds<=120&&l.nodes>0&&l.nodes<=10000000&&l.depth>=0&&l.depth<=40&&l.memory_mb>0&&l.memory_mb<=1024))throw std::invalid_argument("Invalid search limits");auto s=compact(state);if(algorithm=="ida_star"&&l.pattern)patterns();Meter m{l};Result r;try{if(algorithm=="bfs")r.path=bfs(s,m);else if(algorithm=="bidirectional")r.path=bidirectional(s,m);else if(algorithm=="iddfs"||algorithm=="ida_star")r.path=depth_search(s,m,algorithm=="ida_star");else throw std::invalid_argument("Unknown algorithm");if(r.path){auto t=s;for(int k:*r.path)t=turn(t,k);if(t!=goal)throw std::logic_error("Invalid native solution");r.status="solved";}}catch(const Stop&e){r.status=e.what();}r.elapsed_ms=m.elapsed();r.expanded=m.expanded;r.generated=m.generated;r.peak=m.peak;r.edges=std::move(m.edges);r.samples=std::move(m.samples);return r;}
}
