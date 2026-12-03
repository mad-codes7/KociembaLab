#include "cube.hpp"
#include <iostream>
using namespace kl;
void check(bool v){if(!v)throw std::runtime_error("Native invariant failed");}
int main(){auto goal=compact(solved);for(int m=0;m<18;m++){int inv=m%3==0?m+2:m%3==2?m-2:m;check(turn(turn(goal,m),inv)==goal);}
for(int seed=0;seed<100;seed++){auto [moves,s]=scramble(30,seed);auto c=compact(s);check(from_compact(c)==s);for(int m=0;m<18;m++)check(turn(c,m)==compact(kl::apply_move(s,m)));}
auto s=solved;std::swap(s[5],s[10]);bool invalid=false;try{compact(s);}catch(const std::invalid_argument&){invalid=true;}check(invalid);std::cout<<"Native cube invariants passed\n";}
