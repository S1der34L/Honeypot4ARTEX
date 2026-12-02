# StudentsDataToolsPayload

## C2 archive

原先依赖仓库根目录的 `StudentsDataToolsSDK`（Mythic Poseidon 的 c-archive）

构建前请重新生成并放到仓库根目录，或显式指定路径：

```bash
make SDK_ARCHIVE=/path/to/StudentsDataToolsSDK static
```

archive 需要导出 `void RunMain(void)`，声明见 [StudentsDataToolsSDK.h](StudentsDataToolsSDK.h)；
