#include "cube.hpp"
#include <pybind11/pybind11.h>
#include <pybind11/stl.h>
namespace py=pybind11;
using namespace kl;
static State unpack(py::bytes b){std::string s=b;if(s.size()!=40)throw std::invalid_argument("Invalid compact length");State a{};std::copy(s.begin(),s.end(),a.begin());return a;}
static py::bytes pack(const State& a){return py::bytes(reinterpret_cast<const char*>(a.data()),a.size());}
PYBIND11_MODULE(kl_native,m){
 m.attr("engine")="C++20";
 m.def("apply",[](const std::string&s,const std::string& move){return kl::apply(s,move_id(move));});
 m.def("sequence",&kl::sequence);
 m.def("compact",[](const std::string&s){return pack(kl::compact(s));});
 m.def("from_compact",[](py::bytes b){return kl::from_compact(unpack(b));});
 m.def("compact_turn",[](py::bytes b,const std::string& move){return pack(kl::turn(unpack(b),move_id(move)));});
 m.def("coordinates",[](const std::string&s){return kl::coordinates(kl::compact(s));});
 m.def("scramble",&kl::scramble);
 m.def("allowed",[](const std::string&a,const std::string&b){return kl::allowed(a.empty()?-1:move_id(a),move_id(b));});
 m.def("cubies",[](const std::string&s){auto a=kl::compact(s);std::map<std::string,std::vector<int>> r;for(auto [name,p,n]:std::vector<std::tuple<std::string,int,int>>{{"cp",0,8},{"co",8,8},{"ep",16,12},{"eo",28,12}})r[name]=std::vector<int>(a.begin()+p,a.begin()+p+n);return r;});
}
