package net.guzhenren.daotu.net;

import java.util.ArrayList;
import java.util.List;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.ResourceLocation;
import net.neoforged.neoforge.network.handling.IPayloadContext;

public record ChronicleStatePayload(List<String> rows) implements CustomPacketPayload {
    public static final Type<ChronicleStatePayload> TYPE = new Type<>(ResourceLocation.fromNamespaceAndPath("daotu", "chronicle_state"));
    public static final StreamCodec<RegistryFriendlyByteBuf, ChronicleStatePayload> CODEC = StreamCodec.of(
            (b, p) -> { b.writeVarInt(p.rows.size()); for (String row : p.rows) b.writeUtf(row, 160); },
            b -> { int count = b.readVarInt(); if (count < 0 || count > 140) throw new IllegalArgumentException("invalid chronicle count");
                List<String> rows = new ArrayList<>(); for (int i = 0; i < count; i++) rows.add(b.readUtf(160)); return new ChronicleStatePayload(List.copyOf(rows)); });
    @Override public Type<? extends CustomPacketPayload> type() { return TYPE; }
    public static void handle(ChronicleStatePayload payload, IPayloadContext context) {
        context.enqueueWork(() -> net.guzhenren.daotu.client.DaotuClientHandler.receiveChronicle(payload));
    }
}
