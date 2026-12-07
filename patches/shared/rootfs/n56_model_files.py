from core.overlay import SourceItem, SourceOverlay


MODEL_PATHS = {
    "N56": (
        "System/Library/LaunchDaemons/com.apple.jetsamproperties.N56.plist",
        "usr/share/firmware/multitouch/N56.mtprops",
        "Library/Audio/Tunings/N56",
        "System/Library/Frameworks/MediaToolbox.framework/N56",
        "System/Library/PrivateFrameworks/ACTFramework.framework/N56",
    ),
    "N61": (
        "System/Library/LaunchDaemons/com.apple.jetsamproperties.N61.plist",
        "usr/share/firmware/multitouch/N61.mtprops",
        "Library/Audio/Tunings/N61",
        "System/Library/Frameworks/MediaToolbox.framework/N61",
        "System/Library/PrivateFrameworks/ACTFramework.framework/N61",
    ),
}


class RootfsN56ModelFiles(SourceOverlay):
    id = "rootfs.n56_model_files"
    feature = "core"
    scope = "device"
    checkpoint_version = 2
    note = "从本机 SystemA 补 N56 机型文件"
    def _items_for_target(self, ctx):
        model = "N61" if ctx.t.get("device", {}).get("model") == "n61ap" else "N56"
        paths = MODEL_PATHS[model]
        thermal = (f"System/Library/Watchdog/ThermalMonitor.bundle/{model}AP.bundle/Info.plist",
                   f"System/Library/ThermalMonitor/{model}AP-Info.plist")
        return model, tuple(SourceItem(source="device_s1:" + path, dest=path,
                                       op="copy-if-missing", depends_on_signing=False)
                            for path in paths) + (
            SourceItem(source="device_s1:" + thermal[0], dest=thermal[1],
                       op="copy-if-missing", depends_on_signing=False,
                       mode=0o644, uid=0, gid=0, check={"plist": True}),
            SourceItem(source="device_s1:System/Library/ProductDocuments/RegulatoryImages",
                       dest="System/Library/ProductDocuments/RegulatoryImages",
                       op="copy", depends_on_signing=False),
        )

    def apply(self, ctx, art=None):
        self.model, self.items = self._items_for_target(ctx)
        self.note = f"从本机 SystemA 补 {self.model} 机型文件"
        super().apply(ctx, art)
        if self.model == "N61":
            ctx.patch_reports[self.id] = {"model_assets": "N61 native iOS 12", "regulatory_images": "N61 native"}
            return
        from patches.shared.impl.rootfs.regulatory_model import reader

        session = ctx.ssh
        helper = self.mount + "/.n56-regulatory-model"
        session.deploy_path(reader(ctx), helper, uid=0, gid=0)
        session.sh(f'chmod 755 "{helper}"')
        try:
            model = session.sh(f'"{helper}"').decode().strip()
        finally:
            session.sh(f'rm -f "{helper}"')
        # SettingsFoundation uses DeviceVariant=A as its N56 fallback. Match
        # that lookup to the physical model's original certification image.
        variant = {"A1522": "A", "A1524": "B"}.get(model)
        if variant is None:
            raise ValueError("N56 regulatory model is unknown: " + model)
        if variant == "B":
            images = self.mount + "/System/Library/ProductDocuments/RegulatoryImages/"
            suffix = "_3only_@3x~iphone.png"
            session.sh(f'cp -p "{images}RegulatoryInfo-N56AP-B{suffix}" '
                       f'"{images}RegulatoryInfo-N56AP-A{suffix}"')
        ctx.patch_reports[self.id] = {"regulatory_model": model, "regulatory_image_variant": variant}
        session.sync()
