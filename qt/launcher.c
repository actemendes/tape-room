#define UNICODE
#define _UNICODE
#include <windows.h>
#include <wchar.h>
static wchar_t base[32768],python[32768];
int WINAPI wWinMain(HINSTANCE current,HINSTANCE previous,PWSTR arguments,int show){
    DWORD n=GetModuleFileNameW(NULL,base,32768);
    if(!n || n>=32720)return 1;
    wchar_t *slash=wcsrchr(base,L'\\');
    if(!slash)return 1;
    wcscpy(slash+1,L"runtime");
    wcscpy(python,base);wcscat(python,L"\\pythonw.exe");
    wchar_t command[128]=L"pythonw.exe -I -B app.py";
    if(!wcscmp(arguments,L"--smoke"))wcscat(command,L" --smoke");
    STARTUPINFOW si={0};si.cb=sizeof(si);PROCESS_INFORMATION pi={0};
    if(!CreateProcessW(python,command,NULL,NULL,FALSE,0,NULL,base,&si,&pi)){
        MessageBoxW(NULL,L"Распакуйте всю папку TapeRoom, включая runtime.",L"Tape Room",MB_ICONERROR);return 1;
    }
    CloseHandle(pi.hThread);WaitForSingleObject(pi.hProcess,INFINITE);
    DWORD code=0;GetExitCodeProcess(pi.hProcess,&code);CloseHandle(pi.hProcess);
    if(code)MessageBoxW(NULL,L"Не удалось запустить Tape Room. Проверьте полноту распаковки архива.",L"Tape Room",MB_ICONERROR);
    return code;
}
