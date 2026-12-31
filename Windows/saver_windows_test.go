//go:build windows

package main

import (
	"unsafe"
)

// Fail at cross-compile time if Win32 receives a truncated buffer.
// WNDCLASSW and PAINTSTRUCT differ between x86 and x64/ARM64.
const saverWord = unsafe.Sizeof(uintptr(0))

var _ [8 + 8*saverWord]byte = [unsafe.Sizeof(saverClass{})]byte{}

// Go 1.20's vet uses the unpadded size of the last field. Check both
// the final buffer offset and the array stride, including x64 tail padding.
const paintStride = unsafe.Sizeof([2]saverPaint{}) - unsafe.Sizeof(saverPaint{})

var _ [28 + saverWord]byte = [unsafe.Offsetof(saverPaint{}.reserved)]byte{}
var _ [56 + 2*saverWord]byte = [paintStride]byte{}
var _ [16 + 4*saverWord]byte = [unsafe.Sizeof(saverMsg{})]byte{}
