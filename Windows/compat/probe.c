// GUI smoke test for a disposable, offline Windows Embedded Standard 7 SP1 VM.
// Place the public release's SpringLeaf.exe next to this probe, without renaming it.
#define _WIN32_WINNT 0x0601
#ifndef UNICODE
#define UNICODE
#endif
#include <windows.h>
#include <stdio.h>
#include <stdarg.h>
#include <string.h>
#include <wchar.h>

#define COUNT(a) (sizeof(a) / sizeof((a)[0]))
static HANDLE serial = INVALID_HANDLE_VALUE, logFile = INVALID_HANDLE_VALUE;
static HANDLE mainProcess, saverProcess;
static DWORD mainPid, saverPid;
static WCHAR app[MAX_PATH], folder[MAX_PATH];

static void startLog(void) {
    logFile = CreateFileW(L"C:\\leaf-probe.log", GENERIC_WRITE, FILE_SHARE_READ,
                          NULL, CREATE_ALWAYS, FILE_ATTRIBUTE_NORMAL, NULL);
    serial = CreateFileW(L"\\\\.\\COM1", GENERIC_READ | GENERIC_WRITE, 0, NULL,
                         OPEN_EXISTING, FILE_ATTRIBUTE_NORMAL, NULL);
    if (serial != INVALID_HANDLE_VALUE) {
        DCB d = {0};
        d.DCBlength = sizeof(d);
        d.BaudRate = CBR_115200;
        d.fBinary = TRUE;
        d.ByteSize = 8;
        d.StopBits = ONESTOPBIT;
        d.Parity = NOPARITY;
        SetCommState(serial, &d);
        COMMTIMEOUTS times = {0,0,0,2,1000};
        SetCommTimeouts(serial, &times);
    }
}

static void report(const char *format, ...) {
    char buf[4096];
    va_list args;
    va_start(args,format);
    vsnprintf(buf,sizeof(buf)-3,format,args);
    va_end(args);
    buf[sizeof(buf)-3]=0;
    strcat(buf,"\r\n");
    DWORD written, size=(DWORD)strlen(buf);
    if (logFile != INVALID_HANDLE_VALUE) {
        WriteFile(logFile,buf,size,&written,NULL);
        FlushFileBuffers(logFile);
    }
    if (serial != INVALID_HANDLE_VALUE) WriteFile(serial,buf,size,&written,NULL);
}

static void text(const char *label, const WCHAR *s) {
    char buf[3200] = {0};
    WideCharToMultiByte(CP_UTF8,0,s,-1,buf,sizeof(buf),NULL,NULL);
    report("%s%s",label,buf);
}

static DWORD owner(HWND w) {
    DWORD pid = 0;
    GetWindowThreadProcessId(w,&pid);
    return pid;
}

static BOOL CALLBACK describeChild(HWND w, LPARAM unused) {
    WCHAR s[768]={0};
    DWORD_PTR result=0;
    (void)unused;
    if (SendMessageTimeoutW(w,WM_GETTEXT,COUNT(s),(LPARAM)s,
                            SMTO_ABORTIFHUNG | SMTO_BLOCK,500,&result) && result)
        text("  text: ",s);
    return TRUE;
}

static BOOL CALLBACK describeWindow(HWND w, LPARAM unused) {
    WCHAR cls[100]={0}, title[256]={0};
    DWORD pid=owner(w);
    (void)unused;
    if (!IsWindowVisible(w)) return TRUE;
    GetClassNameW(w,cls,COUNT(cls));
    if (pid != mainPid && pid != saverPid && wcscmp(cls,L"#32770")) return TRUE;
    GetWindowTextW(w,title,COUNT(title));
    text("Window class: ",cls);
    text("Window title: ",title);
    EnumChildWindows(w,describeChild,0);
    return TRUE;
}

#define CHECK(condition) do { if (!(condition)) { \
    report("FAIL line %d: %s (lastError=%lu)",__LINE__,#condition,GetLastError()); \
    return FALSE; } } while (0)

static BOOL checkSystem(void) {
    typedef LONG (WINAPI *VersionFn)(OSVERSIONINFOEXW *);
    VersionFn getVersion=(VersionFn)GetProcAddress(GetModuleHandleW(L"ntdll.dll"),"RtlGetVersion");
    OSVERSIONINFOEXW v={0};
    SYSTEM_INFO si={0};
    WCHAR name[256]={0};
    DWORD size=sizeof(name);
    v.dwOSVersionInfoSize=sizeof(v);
    CHECK(getVersion && getVersion(&v)==0);
    GetNativeSystemInfo(&si);
    CHECK(RegGetValueW(HKEY_LOCAL_MACHINE,L"SOFTWARE\\Microsoft\\Windows NT\\CurrentVersion",
                       L"ProductName",RRF_RT_REG_SZ,NULL,name,&size)==ERROR_SUCCESS);
    text("ProductName=",name);
    report("OS=%lu.%lu.%lu SP=%u ProductType=%u nativeCPU=%u processBits=%u",
           v.dwMajorVersion,v.dwMinorVersion,v.dwBuildNumber,v.wServicePackMajor,
           v.wProductType,si.wProcessorArchitecture,(unsigned)(8*sizeof(void *)));
    HKEY key;
    LONG result=RegOpenKeyExW(HKEY_LOCAL_MACHINE,L"SYSTEM\\CurrentControlSet\\Control\\MiniNT",
                              0,KEY_READ,&key);
    if (result==ERROR_SUCCESS) RegCloseKey(key);
    CHECK(result==ERROR_FILE_NOT_FOUND || result==ERROR_PATH_NOT_FOUND);
    CHECK(v.dwMajorVersion==6 && v.dwMinorVersion==1 && v.dwBuildNumber==7601);
    CHECK(v.wServicePackMajor==1 && v.wProductType==VER_NT_WORKSTATION);
    CHECK(si.wProcessorArchitecture == (sizeof(void*)==8 ? PROCESSOR_ARCHITECTURE_AMD64 : PROCESSOR_ARCHITECTURE_INTEL));
    CHECK(wcsstr(name,L"Embedded") || wcsstr(name,L"embedded"));
    report("PASS full WES7 SP1 runtime, MiniNT absent");
    return TRUE;
}

static HWND visibleWindow(const WCHAR *cls, DWORD pid) {
    for (int i=0; i<300; ++i) {
        HWND w=FindWindowW(cls,NULL);
        if (w && IsWindowVisible(w) && (!pid || owner(w)==pid)) return w;
        DWORD code;
        if (GetExitCodeProcess(mainProcess,&code) && code!=STILL_ACTIVE) {
            report("App exited early code=0x%08lx",code);
            return NULL;
        }
        Sleep(200);
    }
    text("Timeout waiting for ",cls);
    return NULL;
}

static BOOL sendToWindow(HWND w, UINT msg, WPARAM arg, LPARAM data) {
    DWORD_PTR reply=0;
    CHECK(w && IsWindowVisible(w));
    CHECK(SendMessageTimeoutW(w,msg,arg,data,SMTO_ABORTIFHUNG|SMTO_BLOCK,30000,&reply));
    return TRUE;
}

static BOOL click(HWND w,int id) {
    HWND button=GetDlgItem(w,id);
    CHECK(button && IsWindowEnabled(button));
    return sendToWindow(button,BM_CLICK,0,0);
}

static BOOL label(HWND w,int id,const WCHAR *expected,BOOL partial) {
    WCHAR s[256]={0};
    CHECK(sendToWindow(GetDlgItem(w,id),WM_GETTEXT,COUNT(s),(LPARAM)s));
    text("UI: ",s);
    if (partial ? !wcsstr(s,expected) : wcscmp(s,expected)!=0) {
        text("Expected: ",expected);
        return FALSE;
    }
    return TRUE;
}

static BOOL checkDate(HWND w,int delta) {
    SYSTEMTIME d;
    FILETIME ft;
    ULARGE_INTEGER ticks;
    WCHAR expected[64];
    GetLocalTime(&d);
    CHECK(SystemTimeToFileTime(&d,&ft));
    ticks.LowPart=ft.dwLowDateTime;
    ticks.HighPart=ft.dwHighDateTime;
    ticks.QuadPart+=delta*864000000000LL;
    ft.dwLowDateTime=ticks.LowPart;
    ft.dwHighDateTime=ticks.HighPart;
    CHECK(FileTimeToSystemTime(&ft,&d));
    wsprintfW(expected,L"%04u 年 %02u 月 %02u 日",d.wYear,d.wMonth,d.wDay);
    CHECK(label(w,106,expected,FALSE));
    report("PASS local date offset=%d",delta);
    return TRUE;
}

static BOOL startApp(HWND *w) {
    STARTUPINFOW start={0};
    PROCESS_INFORMATION pi={0};
    start.cb=sizeof(start);
    CHECK(CreateProcessW(app,NULL,NULL,NULL,FALSE,0,NULL,folder,&start,&pi));
    CloseHandle(pi.hThread);
    mainProcess=pi.hProcess;
    mainPid=pi.dwProcessId;
    report("Started SpringLeaf.exe pid=%lu",mainPid);
    *w=visibleWindow(L"SpringLeafCalendarWindow.v2",mainPid);
    CHECK(*w);
    CHECK(label(*w,126,L"2.3.3",TRUE));
    CHECK(checkDate(*w,0));
    return TRUE;
}

// On an embedded image without COM1, the host can read this window-only
// capture and the probe log from the test disk after the VM stops.
static void captureClient(HWND w,const char *name,int width,int height) {
    if (width<=0 || height<=0 || width>4096 || height>4096) return;
    HDC dc=GetDC(w), mem=CreateCompatibleDC(dc);
    BITMAPINFO info={0};
    BITMAPINFOHEADER *hdr=&info.bmiHeader;
    hdr->biSize=sizeof(*hdr);
    hdr->biWidth=width;
    hdr->biHeight=-height;
    hdr->biPlanes=1;
    hdr->biBitCount=32;
    hdr->biSizeImage=width*height*4;
    void *pixels=NULL;
    HBITMAP img=CreateDIBSection(dc,&info,DIB_RGB_COLORS,&pixels,NULL,0);
    if (img && mem && pixels) {
        HGDIOBJ old=SelectObject(mem,img);
        if (BitBlt(mem,0,0,width,height,dc,0,0,SRCCOPY)) {
            GdiFlush();
            char filename[64];
            snprintf(filename,sizeof(filename),"C:\\leaf-%s.bmp",name);
            HANDLE file=CreateFileA(filename,GENERIC_WRITE,0,NULL,CREATE_ALWAYS,FILE_ATTRIBUTE_NORMAL,NULL);
            if (file!=INVALID_HANDLE_VALUE) {
                BITMAPFILEHEADER head={0};
                head.bfType=0x4d42;
                head.bfOffBits=sizeof(head)+sizeof(*hdr);
                head.bfSize=head.bfOffBits+hdr->biSizeImage;
                DWORD n;
                WriteFile(file,&head,sizeof(head),&n,NULL);
                WriteFile(file,hdr,sizeof(*hdr),&n,NULL);
                WriteFile(file,pixels,hdr->biSizeImage,&n,NULL);
                FlushFileBuffers(file);
                CloseHandle(file);
            }
        }
        SelectObject(mem,old);
    }
    if (img) DeleteObject(img);
    if (mem) DeleteDC(mem);
    if (dc) ReleaseDC(w,dc);
}

static BOOL shot(HWND w,const char *name) {
    SetForegroundWindow(w);
    BringWindowToTop(w);
    RedrawWindow(w,NULL,NULL,RDW_INVALIDATE|RDW_ALLCHILDREN|RDW_UPDATENOW);
    Sleep(1400);
    RECT r;
    CHECK(IsWindowVisible(w) && GetClientRect(w,&r) && r.right>=320 && r.bottom>=200);
    report("Visible pid=%lu area=%ldx%ld",owner(w),r.right,r.bottom);
    captureClient(w,name,r.right,r.bottom);
    report("SHOT %s",name);
    Sleep(3000);
    CHECK(IsWindowVisible(w));
    return TRUE;
}

static BOOL waitExit(HANDLE *p) {
    DWORD code;
    CHECK(WaitForSingleObject(*p,20000)==WAIT_OBJECT_0);
    CHECK(GetExitCodeProcess(*p,&code));
    report("Exited code=0x%08lx",code);
    CHECK(code==0);
    CloseHandle(*p);
    *p=NULL;
    return TRUE;
}

static BOOL run(void) {
    HWND w;
    DWORD n=GetModuleFileNameW(NULL,folder,COUNT(folder));
    CHECK(n && n<COUNT(folder));
    WCHAR *sep=wcsrchr(folder,L'\\');
    CHECK(sep);
    sep[1]=0;
    CHECK(wcslen(folder)+16<COUNT(app));
    wcscpy(app,folder);
    wcscat(app,L"SpringLeaf.exe");
    CHECK(checkSystem());
    // Wait for normal interactive logon and for the shell to settle.
    HWND tray=NULL;
    for (int i=0; i<240; ++i) {
        tray=FindWindowW(L"Shell_TrayWnd",NULL);
        if (tray && IsWindowVisible(tray)) break;
        Sleep(500);
    }
    report("Explorer taskbar visible=%d",tray && IsWindowVisible(tray));
    Sleep(9000);
    CHECK(startApp(&w));
    CHECK(label(w,117,L"语录出处",FALSE));
    CHECK(shot(w,"first"));
    CHECK(click(w,107) && checkDate(w,1));
    CHECK(click(w,108) && checkDate(w,0));
    CHECK(click(w,105) && checkDate(w,-1));
    CHECK(sendToWindow(w,WM_POWERBROADCAST,PBT_APMRESUMEAUTOMATIC,0) && checkDate(w,0));
    CHECK(click(w,123) && label(w,117,L"歌曲信息",FALSE) && checkDate(w,0));
    CHECK(shot(w,"theme"));
    CHECK(click(w,110));
    HWND s=visibleWindow(L"SpringLeafScreenSaver",0);
    CHECK(s);
    saverPid=owner(s);
    CHECK(saverPid && saverPid!=mainPid);
    saverProcess=OpenProcess(SYNCHRONIZE|PROCESS_QUERY_LIMITED_INFORMATION,FALSE,saverPid);
    CHECK(saverProcess);
    WCHAR path[MAX_PATH];
    n=COUNT(path);
    CHECK(QueryFullProcessImageNameW(saverProcess,0,path,&n) && !_wcsicmp(path,app));
    CHECK(shot(s,"saver"));
    CHECK(PostMessageW(s,WM_KEYDOWN,VK_ESCAPE,0) && waitExit(&saverProcess));
    CHECK(PostMessageW(w,WM_CLOSE,0,0) && waitExit(&mainProcess));
    CHECK(startApp(&w));
    CHECK(label(w,117,L"歌曲信息",FALSE));
    CHECK(click(w,122) && label(w,117,L"语录出处",FALSE) && checkDate(w,0));
    CHECK(PostMessageW(w,WM_CLOSE,0,0) && waitExit(&mainProcess));
    report("PASS second launch and theme persistence");
    return TRUE;
}

int WINAPI wWinMain(HINSTANCE instance,HINSTANCE prev,PWSTR cmd,int show) {
    (void)instance; (void)prev; (void)cmd; (void)show;
    startLog();
    report("PROBE START");
    // Group the app and its preview child for cleanup even after a timeout.
    HANDLE job=CreateJobObjectW(NULL,NULL);
    if (job) {
        JOBOBJECT_EXTENDED_LIMIT_INFORMATION info={0};
        info.BasicLimitInformation.LimitFlags=JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE;
        if (!SetInformationJobObject(job,JobObjectExtendedLimitInformation,&info,sizeof(info)) ||
            !AssignProcessToJobObject(job,GetCurrentProcess())) {
            CloseHandle(job);
            job=NULL;
        }
    }
    BOOL passed=run();
    if (!passed) {
        EnumWindows(describeWindow,0);
        report("SHOT error");
        Sleep(3000);
        if (mainProcess) TerminateProcess(mainProcess,1);
    }
    report("RESULT %s",passed ? "PASS" : "FAIL");
    if (logFile!=INVALID_HANDLE_VALUE) CloseHandle(logFile);
    if (serial!=INVALID_HANDLE_VALUE) CloseHandle(serial);
    // The final job handle closes as this process exits.
    return passed ? 0 : 1;
}
