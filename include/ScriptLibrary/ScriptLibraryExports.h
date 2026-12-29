#ifndef BW2_DECOMP_SCRIPTLIBRARY_EXPORTS_INCLUDED_H
#define BW2_DECOMP_SCRIPTLIBRARY_EXPORTS_INCLUDED_H

#include "bw2/types.h"

enum ScriptLibraryStatus
{
	SCRIPT_LIBRARY_OK = 0
};

#ifdef __cplusplus
extern "C"
{
#endif

	// BW2W120 10004160 (ScriptLibraryR)
	int __cdecl Process(int mode);

	// BW2W120 10004170 (ScriptLibraryR)
	int __cdecl UnInitialise(void);

	// BW2W120 10004420 (ScriptLibraryR)
	int __cdecl Version(void);

#ifdef __cplusplus
}
#endif

#endif /* BW2_DECOMP_SCRIPTLIBRARY_EXPORTS_INCLUDED_H */
