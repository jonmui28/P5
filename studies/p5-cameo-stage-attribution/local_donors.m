function [donor_ids, donor_rows] = local_donors(composition, ids)
% Reassign only scans on currently acquired rows, leaving the archive intact.
ids = ids(:);
n = numel(ids);
assert(size(composition,1)==n && isequal(ids,sort(unique(ids))));
fractions = composition ./ sum(composition,2);
[left,right] = find(triu(true(n),1));
distance = sqrt(sum((fractions(left,:)-fractions(right,:)).^2,2));
[~,order] = sortrows([distance,ids(left),ids(right)],[1 2 3]);
donor_rows = 1:n;
available = true(1,n);
for index = order(:)'
    a = left(index);
    b = right(index);
    if available(a) && available(b)
        donor_rows([a b]) = [b a];
        available([a b]) = false;
    end
end
assert(nnz(available)==mod(n,2) && isequal(donor_rows(donor_rows),1:n));
donor_ids = reshape(ids(donor_rows),1,[]);
end
