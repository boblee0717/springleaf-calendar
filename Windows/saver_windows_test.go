//go:build windows

package main

import (
	"unsafe"
)

// Fail at cross-compile time if Win32 receives a truncated buffer.
// WNDCLASSW and PAINTSTRUCT differ between x86 and x64/ARM64.
const saverWord = unsafe.Sizeof(uintptr(0))

var _ [8 + 8*saverWord]byte = [unsafe.Sizeof(saverClass{})]byte{}
var _ [56 + 2*saverWord]byte = [unsafe.Sizeof(saverPaint{})]byte{}
var _ [16 + 4*saverWord]byte = [unsafe.Sizeof(saverMsg{})]byte{}
