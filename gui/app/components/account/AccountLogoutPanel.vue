<script setup lang="ts">
import {
  KeyRound,
  LockKeyhole,
  Trash,
} from "@lucide/vue";

const { data: me } = useMeQuery();
const { logout: _logout, isLoading } = useLogout();
const { $toast } = useNuxtApp();

async function logout() {
	try {
		await _logout();
	} catch {
		$toast.error("Une erreur s'est produite");
	}
}
</script>

<template>
  <Panel class="AccountLogoutPanel">
    <!-- Banner -->
    <PanelBanner :icon="LockKeyhole">
      Connecté en tant que {{ me?.email }}
    </PanelBanner>

    <section>
      <h2>Actions</h2>
      <SlabList light>
        <Slab
          :icon="KeyRound"
          target="/me/account/change-password"
          chevron
        >
					Changer mon mot de passe
        </Slab>
        <Slab
          :icon="Trash"
          target="/me/account/delete"
          chevron
        >
					Supprimer mon compte
        </Slab>
      </SlabList>
    </section>

    <section>
      <TextButton
        aspect="outline"
        size="large"
        :loading="isLoading"
        :disabled="isLoading"
        @click="logout"
      >
        Se déconnecter
      </TextButton>
    </section>

  </Panel>
</template>

<style scoped lang="scss">
.actions {
  display: flex;
  flex-direction: column;
  gap: $space-3;
}


.Panel {
  :deep(.content) {
		gap: 2rem;

    section {
      display: flex;
      flex-direction: column;
      gap: $space-2;

      h2 {
        color: $text-secondary;
        font-size: 0.8125rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        padding: 0 $space-4;
        margin: 0;
      }

      .SlabList {
        background: $bg-surface;
        border-radius: $radius-md;
        box-shadow: $shadow-sm;
        overflow: hidden;
      }

    }
  }
}

</style>
