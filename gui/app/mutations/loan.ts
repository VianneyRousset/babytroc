export const useAcceptLoanRequestMutation = defineMutation(() => {
	const { $api, $toast } = useNuxtApp();
	const queryCache = useQueryCache();

	return useMutation({
		mutation: ({
			itemId,
			loanRequestId,
		}: {
			itemId: number;
			loanRequestId: number;
		}) =>
			$api("/v1/me/items/{item_id}/requests/{loan_request_id}/accept", {
				method: "POST",
				path: {
					item_id: itemId,
					loan_request_id: loanRequestId,
				},
			}),
		onSuccess: () => $toast.success("Demande d'emprunt acceptée."),
		onError: () =>
			$toast.error("Échec de l'acceptation de la demande d'emprunt."),
		onSettled: (_data, _error, { itemId }) => {
			queryCache.invalidateQueries({
				key: ["me", "items", itemId, "requests"],
			});
			queryCache.invalidateQueries({
				key: ["me", "loans"],
			});
		},
	});
});

export const useRejectLoanRequestMutation = defineMutation(() => {
	const { $api, $toast } = useNuxtApp();
	const queryCache = useQueryCache();

	return useMutation({
		mutation: ({
			itemId,
			loanRequestId,
		}: {
			itemId: number;
			loanRequestId: number;
		}) =>
			$api("/v1/me/items/{item_id}/requests/{loan_request_id}/reject", {
				method: "POST",
				path: {
					item_id: itemId,
					loan_request_id: loanRequestId,
				},
			}),
		onSuccess: () => $toast.success("Demande d'emprunt rejetée."),
		onError: () => $toast.error("Échec du rejet de la demande d'emprunt."),
		onSettled: (_data, _error, { itemId }) => {
			queryCache.invalidateQueries({
				key: ["me", "items", itemId, "requests"],
			});
			queryCache.invalidateQueries({
				key: ["me", "loans"],
			});
		},
	});
});

export const useExecuteLoanRequestMutation = defineMutation(() => {
	const { $api, $toast } = useNuxtApp();
	const queryCache = useQueryCache();

	return useMutation({
		mutation: ({ loanRequestId }: { loanRequestId: number }) =>
			$api("/v1/me/borrowings/requests/{loan_request_id}/execute", {
				method: "POST",
				path: {
					loan_request_id: loanRequestId,
				},
			}),
		onSuccess: () => $toast.success("Emprunt commencé."),
		onError: () => $toast.error("Échec de l'emprunt."),
		onSettled: () =>
			queryCache.invalidateQueries({
				key: ["me", "borrowings"],
			}),
	});
});

export const useEndLoanMutation = defineMutation(() => {
	const { $api, $toast } = useNuxtApp();
	const queryCache = useQueryCache();

	return useMutation({
		mutation: ({ loanId }: { loanId: number }) =>
			$api("/v1/me/loans/{loan_id}/end", {
				method: "POST",
				path: {
					loan_id: loanId,
				},
			}),
		onSuccess: () => $toast.success("Fin de l'emprunt"),
		onError: () => $toast.error("Une erreur s'est produite"),
		onSettled: () =>
			queryCache.invalidateQueries({
				key: ["me", "loans"],
			}),
	});
});
