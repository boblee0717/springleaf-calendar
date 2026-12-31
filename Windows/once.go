package main

import "sync"

// The calendar and its resource tables are immutable. Keep their load
// errors too, so a broken resource cannot trigger repeated parsing.
func loadOnce[T any](read func() (T, error)) func() (T, error) {
	var once sync.Once
	var value T
	var err error
	return func() (T, error) {
		once.Do(func() { value, err = read() })
		return value, err
	}
}
