package net.guzhenren.daotu;

import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.monster.Monster;

/** Exercises production ledger and service logic against local platform fixtures. */
public final class ProgressionRegression {
    private static int checks;

    public static void main(String[] args) {
        ServerPlayer player = new ServerPlayer();
        DaotuRun.setDraws(player, 5);
        DaotuTrialService.accept(player, 99, 5, "combat");
        check(DaotuRun.trialType(player).isEmpty(), "wrong run rejected");
        player.opened = false;
        DaotuTrialService.accept(player, 0, 5, "combat");
        check(DaotuRun.trialType(player).isEmpty(), "closed aperture rejected");
        player.opened = true;
        DaotuTrialService.accept(player, 0, 5, "combat");
        check(DaotuRun.trialType(player).equals("combat"), "combat trial accepted");
        DaotuTrialService.accept(player, 0, 5, "meditation");
        check(DaotuRun.trialType(player).equals("combat"), "second accept rejected");
        DaotuTrialService.onMeditationSecond(player, true);
        DaotuTrialService.onBiome(player, "minecraft:desert");
        check(DaotuRun.trialProgress(player) == 0, "other trial events do not advance combat");
        for (int i = 0; i < 7; i++) DaotuTrialService.onKill(player, new Monster());
        check(DaotuRun.trialProgress(player) == 7, "combat progress recorded");
        check(DaotuRun.pool(player) == 0, "no early reward");
        DaotuTrialService.onKill(player, new Monster());
        check(DaotuRun.trialCompleted(player), "trial completed");
        check(DaotuRun.pool(player) == 72, "reward granted once");
        DaotuTrialService.onKill(player, new Monster());
        check(DaotuRun.pool(player) == 72, "duplicate completion gives no reward");
        DaotuRun.setDraws(player, 10);
        DaotuTrialService.accept(player, 0, 10, "exploration");
        DaotuTrialService.onBiome(player, "minecraft:plains");
        DaotuTrialService.onBiome(player, "minecraft:plains");
        check(DaotuRun.trialProgress(player) == 1, "duplicate biome rejected");
        DaotuTrialService.onBiome(player, "minecraft:forest");
        check(DaotuRun.trialCompleted(player) && DaotuRun.pool(player) == 144, "exploration completes once");

        DaotuRun.setDraws(player, 15);
        DaotuTrialService.accept(player, 0, 15, "journey");
        check(DaotuRun.trialType(player).equals("journey"), "journey accepted");
        DaotuTrialService.onJourneySecond(player, "overworld", 0, 64, 0, 100, true);
        DaotuTrialService.onJourneySecond(player, "overworld", 4, 64, 0, 120, true);
        check(DaotuRun.trialProgress(player) == 4, "normal travel counted");
        DaotuTrialService.onJourneySecond(player, "overworld", 100, 64, 0, 140, true);
        check(DaotuRun.trialProgress(player) == 4, "teleport rejected");
        DaotuTrialService.onJourneySecond(player, "nether", 101, 64, 0, 160, true);
        check(DaotuRun.trialProgress(player) == 4, "dimension change rejected");
        DaotuTrialService.onJourneySecond(player, "nether", 111, 64, 0, 180, true);
        check(DaotuRun.trialProgress(player) == 12, "per-second movement capped");
        DaotuTrialService.onKill(player, new Monster());
        DaotuTrialService.onMeditationSecond(player, true);
        check(DaotuRun.trialProgress(player) == 12, "other trial events do not advance journey");
        for (int i = 1; i <= 124; i++) DaotuTrialService.onJourneySecond(player, "nether", 111 + i * 8, 64, 0, 180 + i * 20, true);
        check(DaotuRun.trialProgress(player) == 1000, "journey progress capped at target");
        check(DaotuRun.trialCompleted(player) && DaotuRun.pool(player) == 216, "journey grants one reward");
        DaotuTrialService.onJourneySecond(player, "nether", 1110, 64, 0, 2700, true);
        check(DaotuRun.pool(player) == 216, "journey reward cannot repeat");

        DaotuRun.setDraws(player, 20);
        DaotuTrialService.accept(player, 0, 20, "meditation");
        check(DaotuRun.trialType(player).equals("meditation"), "meditation accepted");
        DaotuTrialService.onKill(player, new Monster());
        DaotuTrialService.onBiome(player, "minecraft:taiga");
        check(DaotuRun.trialProgress(player) == 0, "other trial events do not advance meditation");
        DaotuTrialService.onMeditationSecond(player, true);
        check(DaotuRun.trialProgress(player) == 1, "meditation advances on meditation second");

        ServerPlayer legacy = new ServerPlayer();
        CompoundTag root = new CompoundTag();
        root.putString("origin", "sanxiu");
        legacy.getPersistentData().put("daotu", root);
        check(DaotuMigrate.migrateIfNeeded(legacy), "old origin migrated");
        check(DaotuRun.draws(legacy) == 8, "origin grants expected draws");
        check(!DaotuMigrate.migrateIfNeeded(legacy), "migration is idempotent");
        check(DaotuRun.draws(legacy) == 8, "repeat migration grants no draws");
        ServerPlayer rankPlayer = new ServerPlayer();
        root = new CompoundTag();
        CompoundTag ranks = new CompoundTag();
        ranks.putInt("jian", 3);
        root.put("rank", ranks);
        root.putString("origin", "sanxiu");
        rankPlayer.getPersistentData().put("daotu", root);
        check(DaotuMigrate.migrateIfNeeded(rankPlayer), "old rank migrated");
        check(DaotuRun.draws(rankPlayer) == 12, "rank takes priority over origin");
        check(!DaotuMigrate.migrateIfNeeded(rankPlayer), "rank migration idempotent");
        System.out.println("PASS: " + checks + " progression fixture checks; migration draw replay is stubbed");
    }

    private static void check(boolean value, String label) {
        checks++;
        if (!value) throw new AssertionError(label);
    }
}
