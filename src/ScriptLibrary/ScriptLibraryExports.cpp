#include "ScriptLibrary/ScriptLibraryExports.h"

#include "ScriptLibrary/ScriptLibraryInternal.h"

// BW2W120 10004160 (ScriptLibraryR)
int __cdecl Process(int mode)
{
	ScriptMachineStep(mode);
	return SCRIPT_LIBRARY_OK;
}

// BW2W120 10004170 (ScriptLibraryR)
int __cdecl UnInitialise(void)
{
	ScriptMachineReboot();
	ScriptMachineShutdown();
	return SCRIPT_LIBRARY_OK;
}
