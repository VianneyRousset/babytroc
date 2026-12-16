export function useDeleteAccount() {
	const { $api } = useNuxtApp();
	const queryCache = useQueryCache();

	const { mutateAsync: deleteAccount, ...mutation } = useMutation({
		mutation: async () => {
			await $api("/v1/me", {
				method: "DELETE",
			});
		},
		onSettled: () => {
			queryCache.invalidateQueries({ key: ["me"] }, "all");
		},
	});

	return { deleteAccount, ...mutation };
}
