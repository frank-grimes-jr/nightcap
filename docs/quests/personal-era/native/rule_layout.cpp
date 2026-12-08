#include <map>
#include <string>
#include <vector>
#include <cstdio>
#include <cstddef>
#include "common/types.h"
#define private public
#include "common/rulesys.h"
#undef private
int main(){printf("{\"size\":%zu,\"active\":%zu,\"name\":%zu,\"ints\":[%zu,%d],\"reals\":[%zu,%d],\"bools\":[%zu,%d],\"strings\":[%zu,%d]}\n",sizeof(RuleManager),offsetof(RuleManager,m_activeRuleset),offsetof(RuleManager,m_activeName),offsetof(RuleManager,m_RuleIntValues),RuleManager::IntRuleCount,offsetof(RuleManager,m_RuleRealValues),RuleManager::RealRuleCount,offsetof(RuleManager,m_RuleBoolValues),RuleManager::BoolRuleCount,offsetof(RuleManager,m_RuleStringValues),RuleManager::StringRuleCount);}
