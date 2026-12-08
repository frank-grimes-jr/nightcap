#include <atomic>
#include <cstdio>
#include <cstdlib>
#include <dlfcn.h>
#include <new>
#include <unistd.h>
static std::atomic<unsigned long> allocations{0};
void *operator new(std::size_t bytes) {
 const auto index=++allocations; const char *setting=std::getenv("NIGHTCAP_FAIL_NEW_AT");
 const auto fail=setting ? std::strtoul(setting,nullptr,10) : 0;
 if (fail && index==fail) { static const char message[]="FAULT_INJECTED\n";write(2,message,sizeof(message)-1);throw std::bad_alloc(); }
 if (void *p=std::malloc(bytes ? bytes : 1)) { return p; } throw std::bad_alloc();
}
static int probe_main(int,char **,char **) {std::printf("PROBE_MAIN_REACHED %lu\n",allocations.load());return 0;}
extern "C" int __libc_start_main(int (*)(int,char **,char **),int argc,char **argv,void (*init)(),void (*fini)(),void (*rtld_fini)(),void *stack_end) {
 using Start=int (*)(int (*)(int,char **,char **),int,char **,void (*)(),void (*)(),void (*)(),void *);
 auto real=reinterpret_cast<Start>(dlsym(RTLD_NEXT,"__libc_start_main"));
 return real(probe_main,argc,argv,init,fini,rtld_fini,stack_end);
}
