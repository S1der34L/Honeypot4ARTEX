CC ?= cc
CFLAGS ?= -O2 -Wall -Wextra -Wpedantic -std=c11
LDFLAGS ?=
SDK_ARCHIVE ?= ../StudentsDataToolsSDK
LDLIBS := $(SDK_ARCHIVE) -lpthread -ldl -lm

TARGET := StudentsDataTools
SRC := StudentsDataTools.c
HDR := StudentsDataToolsSDK.h

.PHONY: all clean static install-pot

all: $(TARGET)

$(TARGET): $(SRC) $(HDR) $(SDK_ARCHIVE)
	$(CC) $(CFLAGS) -no-pie -o $@ $(SRC) $(LDLIBS) $(LDFLAGS)

static: $(SRC) $(HDR) $(SDK_ARCHIVE)
	$(CC) $(CFLAGS) -static -no-pie -s -o $(TARGET) $(SRC) $(LDLIBS) $(LDFLAGS)

install-pot: $(TARGET)
	install -m 0755 $(TARGET) ../Pot/data/$(TARGET)

clean:
	rm -f $(TARGET)
