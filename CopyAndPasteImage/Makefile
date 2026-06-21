
App.exe: Program.cs
	mcs -r:System.Drawing -r:packages/newtonsoft.json.13.0.3/lib/net40/Newtonsoft.Json.dll -out:App.exe Program.cs

all: App.exe

run: all
	mono App.exe

.PHONY: clean
clean:
	rm -f *.exe *.dll
	rm -f App
	rm -r publish

.PHONY: publish
publish: App.exe
	rm -rfv publish
	mkdir -v publish
	cp -v packages/newtonsoft.json.13.0.3/lib/net40/Newtonsoft.Json.dll publish/
	cp -v App.exe publish/

.PHONY: publish_aot
publish_aot: publish
	cd publish; mono --aot ./App.exe

.PHONY: test
test: publish
	cp -vr testdata/* test.sh publish/
	cd publish; chmod +x test.sh; ./test.sh
	
.PHONY: publish_bundle
publish_bundle: publish
	cd publish; mkbundle --simple --static --no-machine-config --no-config App.exe --deps -o App; mv App ..