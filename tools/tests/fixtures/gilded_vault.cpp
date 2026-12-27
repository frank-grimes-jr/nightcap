#include "gilded_court.h"
#include <cassert>
#include <limits>

int main()
{
	using namespace GildedCourt;
	assert(Door(999842,222,22,0,0,-53,-1780,0));
	assert(Door(999843,223,708,30708,71,300.558f,-118.658f,-27.028f));
	assert(!Door(999842,222,22,1,0,-53,-1780,0));
	assert(!Door(999842,222,22,0,1,-53,-1780,0));
	assert(!Door(999842,223,22,0,0,-53,-1780,0));
	assert(!Door(999842,222,22,0,0,-53,-1780,20));
	assert(!Door(999843,223,708,0,0,300.558f,-118.658f,-27.028f));
	assert(Authorize(500,400,true,708,22,0,0,708,30708));
	assert(Authorize(500,400,true,22,708,30708,71,22,0));
	assert(!Authorize(0,0,true,708,22,0,0,708,30708));
	assert(!Authorize(500,501,true,708,22,0,0,708,30708));
	assert(!Authorize(500,400,false,708,22,0,0,708,30708));
	assert(!Authorize(500,400,true,22,22,0,0,708,30708));
	assert(!Authorize(500,400,true,708,22,0,0,708,0));
	assert(!Authorize(500,400,true,708,22,0,0,708,30709));
	assert(!Authorize(500,400,true,708,22,1,0,708,30708));
	assert(!Authorize(500,400,true,22,708,30708,0,22,0));
	assert(!Authorize(500,400,true,22,708,30708,71,22,1));
	assert(InGallery(Inside.x,Inside.y,Inside.z));
	assert(InGallery(300.558f,-118.658f,-27.028f));
	assert(!InGallery(Outside.x,Outside.y,Outside.z));
	assert(!InGallery(Inside.x,Inside.y,-33));
	assert(!InGallery(Inside.x,Inside.y,28));
	assert(!InGallery(Inside.x+26,Inside.y+26,Inside.z));
	assert(!InGallery(Inside.x+145,Inside.y-145,Inside.z));
	assert(!InGallery(std::numeric_limits<float>::quiet_NaN(),Inside.y,Inside.z));
}
