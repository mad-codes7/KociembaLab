#pragma once
#include <array>
#include <algorithm>
#include <numeric>
#include <stdexcept>
#include <string>
#include <vector>
#include <map>
#include <random>
#include <cstdint>
namespace kl {
using V=std::array<int,3>;
using State=std::array<uint8_t,40>;
inline const std::string faces="URFDLB", solved="UUUUUUUUURRRRRRRRRFFFFFFFFFDDDDDDDDDLLLLLLLLLBBBBBBBBB";
inline const std::array<V,6> normals={V{0,1,0},{1,0,0},{0,0,1},{0,-1,0},{-1,0,0},{0,0,-1}};
inline const std::array<V,6> right={V{1,0,0},{0,0,-1},{1,0,0},{1,0,0},{0,0,1},{-1,0,0}};
inline const std::array<V,6> down={V{0,0,1},{0,-1,0},{0,-1,0},{0,0,-1},{0,-1,0},{0,-1,0}};
inline int dot(V a,V b){return a[0]*b[0]+a[1]*b[1]+a[2]*b[2];}
inline V rotate(V v,V n){V c={n[1]*v[2]-n[2]*v[1],n[2]*v[0]-n[0]*v[2],n[0]*v[1]-n[1]*v[0]};for(int i=0;i<3;i++)c[i]=dot(v,n)*n[i]-c[i];return c;}
using Sticker=std::pair<V,V>;
inline const auto geometry=[] {std::array<Sticker,54> g{};for(int f=0;f<6;f++)for(int i=0;i<9;i++){V p=normals[f];for(int k=0;k<3;k++)p[k]+=(i%3-1)*right[f][k]+(i/3-1)*down[f][k];g[9*f+i]={p,normals[f]};}return g;}();
inline const auto moves=[] {std::vector<std::string> m;for(char f:faces)for(auto suffix:{"","2","'"})m.push_back(std::string(1,f)+suffix);return m;}();
inline int move_id(const std::string& m){auto i=std::find(moves.begin(),moves.end(),m);if(i==moves.end())throw std::invalid_argument("Invalid move");return int(i-moves.begin());}
inline const auto perms=[] {std::array<std::array<int,54>,18> a{};for(int f=0;f<6;f++){auto n=normals[f];for(int i=0;i<54;i++){auto [p,s]=geometry[i];if(dot(p,n)==1){p=rotate(p,n);s=rotate(s,n);}auto it=std::find(geometry.begin(),geometry.end(),Sticker{p,s});if(it==geometry.end())throw std::logic_error("Geometry");a[f*3][i]=int(it-geometry.begin());}for(int i=0;i<54;i++){auto& q=a[f*3];a[f*3+1][i]=q[q[i]];a[f*3+2][i]=q[q[q[i]]];}}return a;}();
inline std::string apply_move(const std::string& s,int m){if(s.size()!=54||m<0||m>=18)throw std::invalid_argument("Invalid state length or move");std::string o=s;for(int i=0;i<54;i++)o[perms[m][i]]=s[i];return o;}
inline std::string sequence(std::string s,const std::vector<std::string>& ms){for(auto& m:ms)s=apply_move(s,move_id(m));return s;}
inline bool allowed(int a,int b){if(a<0)return true;a/=3;b/=3;return a!=b&&!(a==3&&b==0)&&!(a==4&&b==1)&&!(a==5&&b==2);}
inline const std::array<std::array<int,3>,8> corners={{{8,9,20},{6,18,38},{0,36,47},{2,45,11},{29,26,15},{27,44,24},{33,53,42},{35,17,51}}};
inline const std::array<std::array<int,2>,12> edges={{{5,10},{7,19},{3,37},{1,46},{32,16},{28,25},{30,43},{34,52},{23,12},{21,41},{50,39},{48,14}}};
inline int parity(const State& s,int offset,int n){int p=0;for(int i=0;i<n;i++)for(int j=i+1;j<n;j++)p^=s[offset+i]>s[offset+j];return p;}
template<size_t N,size_t K> inline void decode(const std::string& s,const std::array<std::array<int,K>,N>& groups,State& out,int pos,int ori){
 std::array<bool,N> seen{};int sum=0;
 for(size_t i=0;i<N;i++){int found=-1,orientation=0;for(size_t j=0;j<N;j++)for(size_t k=0;k<K;k++){bool ok=true;for(size_t t=0;t<K;t++)if(s[groups[i][(t+k)%K]]!=solved[groups[j][t]])ok=false;if(ok){if(found!=-1)throw std::invalid_argument("Ambiguous cubie");found=int(j);orientation=int(k);}}if(found<0)throw std::invalid_argument(K==3?"Invalid corner":"Invalid edge");if(seen[found])throw std::invalid_argument("Duplicate cubie");seen[found]=true;out[pos+i]=found;out[ori+i]=orientation;sum+=orientation;}
 if(sum%K)throw std::invalid_argument("Unsolvable orientation or parity");
}
inline State compact(const std::string& s){if(s.size()!=54)throw std::invalid_argument("Invalid color counts or centers");for(int i=0;i<6;i++)if(std::count(s.begin(),s.end(),faces[i])!=9||s[i*9+4]!=faces[i])throw std::invalid_argument("Invalid color counts or centers");State out{};decode(s,corners,out,0,8);decode(s,edges,out,16,28);if(parity(out,0,8)!=parity(out,16,12))throw std::invalid_argument("Unsolvable orientation or parity");return out;}
inline const auto transitions=[] {std::array<State,18> a{};for(int m=0;m<18;m++)a[m]=compact(apply_move(solved,m));return a;}();
inline State turn(const State& s,int m){if(m<0||m>=18)throw std::invalid_argument("Invalid move");const auto& t=transitions[m];State out{};for(int i=0;i<8;i++){out[i]=s[t[i]];out[8+i]=(s[8+t[i]]+t[8+i])%3;}for(int i=0;i<12;i++){out[16+i]=s[16+t[16+i]];out[28+i]=(s[28+t[16+i]]+t[28+i])%2;}return out;}
template<size_t N,size_t K> inline void encode(std::string& s,const std::array<std::array<int,K>,N>& g,const State& a,int p,int o){std::array<bool,N> seen{};for(size_t i=0;i<N;i++){int j=a[p+i],k=a[o+i];if(j>=int(N)||k>=int(K)||seen[j])throw std::invalid_argument("Invalid compact cubies");seen[j]=true;for(size_t t=0;t<K;t++)s[g[i][t]]=solved[g[j][(t+K-k)%K]];}}
inline std::string from_compact(const State& a){std::string s=solved;encode(s,corners,a,0,8);encode(s,edges,a,16,28);compact(s);return s;}
inline uint64_t rank_perm(const State& a,int p,int n){uint64_t r=0;for(int i=0;i<n;i++){r*=n-i;for(int j=i+1;j<n;j++)r+=a[p+j]<a[p+i];}return r;}
inline uint64_t rank_ori(const State& a,int p,int n,int base){uint64_t r=0;for(int i=0;i<n-1;i++)r=r*base+a[p+i];return r;}
inline std::map<std::string,uint64_t> coordinates(const State& a){return {{"corner_permutation",rank_perm(a,0,8)},{"edge_permutation",rank_perm(a,16,12)},{"corner_twist",rank_ori(a,8,8,3)},{"edge_flip",rank_ori(a,28,12,2)}};}
inline std::pair<std::vector<std::string>,std::string> scramble(int depth,uint64_t seed){if(depth<0||depth>100)throw std::invalid_argument("Depth must be 0–100");std::mt19937_64 rng(seed);std::vector<std::string> ms;std::string s=solved;int prev=-1;for(int i=0;i<depth;i++){std::vector<int> a;for(int m=0;m<18;m++)if(allowed(prev,m))a.push_back(m);prev=a[std::uniform_int_distribution<size_t>(0,a.size()-1)(rng)];ms.push_back(moves[prev]);s=apply_move(s,prev);}return {ms,s};}
}
