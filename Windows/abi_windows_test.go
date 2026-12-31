package main

import "unsafe"

// Match Win32 OPENFILENAMEW and NOTIFYICONDATAW including x64 alignment.
const wordBytes = unsafe.Sizeof(uintptr(0))

var _ [24 + 16*wordBytes]byte = [unsafe.Sizeof(openFileName{})]byte{}
var _ [936 + 5*wordBytes]byte = [unsafe.Sizeof(trayInfo{})]byte{}
var _ [16]byte = [unsafe.Sizeof(localClock{})]byte{}
