#ifndef BW2_DECOMP_SCRIPTLIBRARY_INTERNAL_INCLUDED_H
#define BW2_DECOMP_SCRIPTLIBRARY_INTERNAL_INCLUDED_H

#ifdef __cplusplus
extern "C"
{
#endif

	// BW2W120 1000ad90 (ScriptLibraryR)
	void __cdecl ScriptMachineShutdown(void);

	// BW2W120 1000dcc0 (ScriptLibraryR)
	void __cdecl ScriptMachineStep(int mode);

	// BW2W120 1000eed0 (ScriptLibraryR)
	void __cdecl ScriptMachineReboot(void);

#ifdef __cplusplus
}
#endif

#endif /* BW2_DECOMP_SCRIPTLIBRARY_INTERNAL_INCLUDED_H */
