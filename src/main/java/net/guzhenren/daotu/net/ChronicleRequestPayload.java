package net.guzhenren.daotu.net;

import java.util.ArrayList;
import java.util.List;
import net.guzhenren.daotu.chronicle.ChronicleModels.Milestone;
import net.guzhenren.daotu.chronicle.ChronicleTables;
import net.guzhenren.daotu.chronicle.NbtChronicleRepository;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.neoforged.neoforge.network.PacketDistributor;
import net.neoforged.neoforge.network.handling.IPayloadContext;

public record ChronicleRequestPayload() implements CustomPacketPayload {
    public static final Type<ChronicleRequestPayload> TYPE = new Type<>(ResourceLocation.fromNamespaceAndPath("daotu", "chronicle_request"));
    public static final StreamCodec<RegistryFriendlyByteBuf, ChronicleRequestPayload> CODEC = StreamCodec.of((b, p) -> {}, b -> new ChronicleRequestPayload());
    @Override public Type<? extends CustomPacketPayload> type() { return TYPE; }

    public static void handle(ChronicleRequestPayload request, IPayloadContext context) {
        context.enqueueWork(() -> {
            if (!(context.player() instanceof ServerPlayer player)) return;
            List<String> rows = new ArrayList<>();
            try {
                var state = new NbtChronicleRepository().load(player);
                if (state.isEmpty()) rows.add("尚无纪事记录");
                else {
                    var journal = state.get();
                    rows.add("宗门见闻 · " + journal.faction().discoveredPairs().size() + "/128");
                    rows.add("最近：" + journal.faction().lastFaction() + " / " + journal.faction().lastIdentity());
                    journal.faction().discoveredPairs().stream().sorted().limit(128).map(ChronicleRequestPayload::formatPair).forEach(rows::add);
                    rows.add("功绩峰值：" + journal.merit().peakObserved());
                    for (Milestone m : ChronicleTables.MERIT) rows.add((journal.merit().unlockedEntries().contains(m.id()) ? "已解锁 " : "未解锁 ") + m.displayName() + " · " + m.threshold());
                    rows.add("声望峰值：" + journal.reputation().peakObserved());
                    for (Milestone m : ChronicleTables.REPUTATION) rows.add((journal.reputation().unlockedEntries().contains(m.id()) ? "已解锁 " : "未解锁 ") + m.displayName() + " · " + m.threshold());
                }
            } catch (IllegalStateException e) {
                net.guzhenren.daotu.DaotuMod.LOGGER.warn("纪事读取失败: {}", player.getUUID(), e);
                rows.clear(); rows.add("纪事存档不可读取，请检查服务端日志");
            }
            List<String> safe = rows.stream().limit(140).map(s -> s.length() > 160 ? s.substring(0, 160) : s).toList();
            PacketDistributor.sendToPlayer(player, new ChronicleStatePayload(safe));
        });
    }

    private static String formatPair(String key) {
        try {
            int colon = key.indexOf(':');
            int firstLength = Integer.parseInt(key.substring(0, colon));
            int start = colon + 1, end = start + firstLength;
            if (firstLength < 0 || end >= key.length() || key.charAt(end) != '|') return "记录格式异常";
            int secondColon = key.indexOf(':', end + 1);
            int secondLength = Integer.parseInt(key.substring(end + 1, secondColon));
            int secondStart = secondColon + 1;
            if (secondLength < 0 || secondStart + secondLength != key.length()) return "记录格式异常";
            return key.substring(start, end) + " / " + key.substring(secondStart);
        } catch (RuntimeException e) { return "记录格式异常"; }
    }
}
