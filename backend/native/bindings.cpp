#include "search.hpp"
#include <tuple>
#ifndef _WIN32
#include <sys/resource.h>
#endif
#include <pybind11/pybind11.h>
#include <pybind11/stl.h>
namespace py=pybind11;
using namespace kl;
static State unpack(py::bytes b){std::string s=b;if(s.size()!=40)throw std::invalid_argument("Invalid compact length");State a{};std::copy(s.begin(),s.end(),a.begin());return a;}
static py::bytes pack(const State& a){return py::bytes(reinterpret_cast<const char*>(a.data()),a.size());}
PYBIND11_MODULE(kl_native,m){
 m.attr("engine")="C++20";
 m.def("pattern_sizes",[](){std::vector<size_t> n;{py::gil_scoped_release release;for(auto& p:patterns())n.push_back(p.size());}return n;});
 m.def("heuristic",[](const std::string&s,bool pattern){auto a=kl::compact(s);py::gil_scoped_release release;return kl::heuristic(a,pattern);},py::arg("state"),py::arg("pattern")=true);
 m.def("solve",[](const std::string&s,const std::string&algorithm,double seconds,uint64_t nodes,int depth,double memory_mb,bool pruning,bool pattern,bool trace){
  Limits l{seconds,nodes,depth,memory_mb,pruning,pattern,trace};
  Result r;{py::gil_scoped_release release;r=kl::solve(s,algorithm,l);}
  py::dict out;out["algorithm"]=algorithm;out["engine"]="C++20";out["status"]=r.status;out["verified"]=r.status=="solved";out["optimal"]=r.status=="solved"&&algorithm!="kociemba"&&algorithm!="dfs";out["phase_boundary"]=r.phase_boundary;out["elapsed_ms"]=r.elapsed_ms;out["nodes_expanded"]=r.expanded;out["nodes_generated"]=r.generated;out["peak_search_states"]=r.peak;out["estimated_search_memory_mb"]=r.peak*512.0/1048576;
  if(r.path){std::vector<std::string> ms;for(int m:*r.path)ms.push_back(moves[m]);out["moves"]=py::cast(ms);out["solution_length"]=ms.size();}else{out["moves"]=py::none();out["solution_length"]=py::none();}
  auto hex=[](const State&a){std::string s;for(auto b:a){s+="0123456789abcdef"[b>>4];s+="0123456789abcdef"[b&15];}return s;};
  py::list edges,samples;for(auto&e:r.edges){py::dict d;d["parent"]=hex(e.parent);d["child"]=hex(e.child);d["move"]=moves[e.move];d["side"]=e.reverse?"goal":"start";edges.append(d);}for(auto&v:r.samples){py::dict d;d["generated"]=v.generated;d["expanded"]=v.expanded;d["elapsed_ms"]=v.elapsed_ms;samples.append(d);}out["trace"]=edges;out["samples"]=samples;
  #ifndef _WIN32
  struct rusage usage{};if(getrusage(RUSAGE_SELF,&usage)==0){
  #ifdef __APPLE__
  out["peak_rss_mb"]=usage.ru_maxrss/1048576.0;
  #else
  out["peak_rss_mb"]=usage.ru_maxrss/1024.0;
  #endif
  }
  #endif
  return out;
 },py::arg("state"),py::arg("algorithm"),py::arg("seconds")=5.0,py::arg("nodes")=100000,py::arg("depth")=24,py::arg("memory_mb")=128.0,py::arg("pruning")=true,py::arg("pattern")=true,py::arg("trace")=false);
 m.def("apply",[](const std::string&s,const std::string& move){return kl::apply_move(s,move_id(move));});
 m.def("sequence",&kl::sequence);
 m.def("compact",[](const std::string&s){return pack(kl::compact(s));});
 m.def("from_compact",[](py::bytes b){return kl::from_compact(unpack(b));});
 m.def("compact_turn",[](py::bytes b,const std::string& move){return pack(kl::turn(unpack(b),move_id(move)));});
 m.def("coordinates",[](const std::string&s){return kl::coordinates(kl::compact(s));});
 m.def("scramble",&kl::scramble);
 m.def("allowed",[](const std::string&a,const std::string&b){return kl::allowed(a.empty()?-1:move_id(a),move_id(b));});
 m.def("cubies",[](const std::string&s){auto a=kl::compact(s);std::map<std::string,std::vector<int>> r;for(auto [name,p,n]:std::vector<std::tuple<std::string,int,int>>{{"cp",0,8},{"co",8,8},{"ep",16,12},{"eo",28,12}})r[name]=std::vector<int>(a.begin()+p,a.begin()+p+n);return r;});
}
